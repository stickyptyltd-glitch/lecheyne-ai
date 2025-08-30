# app/ui/dashboard.py
from flask import render_template, request, redirect, url_for, flash, send_file, current_app
from flask_login import login_required, current_user
import os, json, csv
from pathlib import Path

# blueprint must be imported before any @ui_bp.route decorators
from . import ui_bp

from .. import db
from ..models.sales_history import SalesHistory
from ..core.domains import merge_backlink_metrics, rank_candidates, normalize_domain
from ..core.valuation import predict_price, sale_probability, tag_business_model
from ..core.projections import project_profit
from ..core.metrics import inventory_snapshot
from ..forms import DomainUploadForm, APISettingsForm

# ---------- PATHS ----------
ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
IMPORTS_DIR = DATA_DIR / "imports"
DOCS_DIR = ROOT / "docs"
DATA_DIR.mkdir(parents=True, exist_ok=True)
IMPORTS_DIR.mkdir(parents=True, exist_ok=True)
DOCS_DIR.mkdir(parents=True, exist_ok=True)

# ---------- BASIC PAGES ----------

@ui_bp.route("/")
@login_required
def home():
    m = inventory_snapshot()
    return render_template("home.html", m=m, user=current_user)

@ui_bp.route("/sales")
@login_required
def sales():
    sales = SalesHistory.query.order_by(SalesHistory.date.desc()).all()
    return render_template("sales.html", sales=sales)

@ui_bp.route("/sales/add", methods=["POST"])
@login_required
def add_sale():
    domain = (request.form.get("domain") or "").strip().lower()
    profit = request.form.get("profit")
    notes = request.form.get("notes")
    if not domain:
        flash("Domain required.", "error")
        return redirect(url_for("ui.sales"))
    try:
        profit = float(profit or 0)
    except ValueError:
        flash("Profit must be numeric.", "error")
        return redirect(url_for("ui.sales"))
    r = SalesHistory(domain=domain, profit=profit, notes=notes or "")
    db.session.add(r)
    db.session.commit()
    flash("Sale record added.", "success")
    return redirect(url_for("ui.sales"))

# ---------- SETTINGS ----------

@ui_bp.route("/settings", methods=["GET","POST"])
@login_required
def settings():
    """
    Toggle flags that control automation modules.
    Writes to .env for persistence (simple writer).
    """
    root_env = ROOT / ".env"
    if request.method == "POST":
        flags = {
            "NAMECHEAP_API_ENABLED": "true" if request.form.get("namecheap") == "on" else "false",
            "GODADDY_API_ENABLED": "true" if request.form.get("godaddy") == "on" else "false",
            "FLIPPA_EDIT_ENABLED": "true" if request.form.get("flippa_edit") == "on" else "false",
        }
        # load existing .env
        current = {}
        if root_env.exists():
            for line in root_env.read_text(encoding="utf-8", errors="ignore").splitlines():
                if "=" in line and not line.strip().startswith("#"):
                    k, v = line.split("=", 1)
                    current[k.strip()] = v.strip()
        # merge and write
        current.update(flags)
        out = "\n".join(f"{k}={v}" for k, v in current.items())
        root_env.write_text(out + "\n", encoding="utf-8")
        # reflect in process env
        for k, v in flags.items():
            os.environ[k] = v
        flash("Settings saved.", "success")
        return redirect(url_for("ui.settings"))

    return render_template("settings.html", env=os.environ)

# ---------- DATA UPLOADS (CSV/JSON) ----------

@ui_bp.route("/data/upload", methods=["GET","POST"])
@login_required
def upload_data():
    """
    Accept:
      - sales.json (array of rows with domain, status/ask/sold_price/etc.)
      - backlinks.csv (Ahrefs/Majestic/SEMrush export)
    """
    if request.method == "POST":
        f = request.files.get("file")
        if not f or not f.filename:
            flash("Choose a file to upload.", "error")
            return redirect(url_for("ui.upload_data"))
        name = f.filename.lower()
        if name.endswith(".json"):
            dest = DOCS_DIR / "sales.json"
        elif name.endswith(".csv"):
            dest = DATA_DIR / ("backlinks.csv" if any(t in name for t in ("backlink","ahrefs","majestic")) else f.filename)
        else:
            dest = IMPORTS_DIR / f.filename
        dest.parent.mkdir(parents=True, exist_ok=True)
        f.save(dest)
        flash(f"Uploaded → {dest}", "success")
        return redirect(url_for("ui.upload_data"))

    files = {
        "sales_json": str((DOCS_DIR/"sales.json")) if (DOCS_DIR/"sales.json").exists() else None,
        "backlinks_csv": str((DATA_DIR/"backlinks.csv")) if (DATA_DIR/"backlinks.csv").exists() else None,
    }
    return render_template("upload.html", files=files)

# ---------- VALUATION ----------

def _load_sales_json():
    p = DOCS_DIR / "sales.json"
    if not p.exists():
        return []
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return []

def _load_backlinks_csv():
    csvp = DATA_DIR / "backlinks.csv"
    if not csvp.exists():
        return {}
    out = {}
    with csvp.open("r", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)
        for row in reader:
            dom = (row.get("domain") or row.get("Root Domain") or row.get("Target") or "").strip().lower()
            if not dom:
                continue
            def num(*keys):
                for k in keys:
                    v = row.get(k)
                    if v is not None and str(v).strip() != "":
                        try:
                            return float(v)
                        except:
                            pass
                return None
            out[normalize_domain(dom)] = {
                "dr": num("DR","Domain Rating","Trust Flow"),
                "da": num("DA","Domain Authority"),
                "ref_domains": num("Ref domains","Referring domains","RD"),
                "backlinks": num("Backlinks","Total Backlinks"),
                "spam_pct": num("Spam %","Spam Score %"),
                "traffic_est": num("Traffic","Organic Traffic"),
            }
    return out

@ui_bp.route("/valuation")
@login_required
def valuation():
    rows = _load_sales_json()
    bl = _load_backlinks_csv()
    inv = [r for r in rows if r.get("status") in (None,"","unsold","listed")]
    inv = merge_backlink_metrics(inv, bl)
    out = []
    for r in inv:
        dom = normalize_domain(r.get("domain",""))
        if not dom:
            continue
        r["domain"] = dom
        price = predict_price(r)
        prob = sale_probability(r)
        tag = r.get("niche_tag") or tag_business_model(dom)
        out.append({
            "domain": dom,
            "pred_price": price,
            "prob": prob,
            "suggest_ask": max(float(r.get("ask") or 0.0), price),
            "niche_tag": tag,
            "dr": r.get("dr"),
            "da": r.get("da"),
            "rd": r.get("ref_domains"),
            "spam": r.get("spam_pct"),
        })
    ranked = rank_candidates(out)
    return render_template("valuation.html", items=ranked)

# ---------- PROJECTIONS ----------

@ui_bp.route("/projections")
@login_required
def projections():
    rows = _load_sales_json()
    bl = _load_backlinks_csv()
    inv = merge_backlink_metrics([r for r in rows if r.get("status") in (None,"","unsold","listed")], bl)
    months = int(request.args.get("months") or 6)
    proj = project_profit(inv, rows, months=months)
    return render_template("projections.html", proj=proj)

# ---------- CSV IMPORTER → sales_history ----------

@ui_bp.route("/import/csv", methods=["GET","POST"])
@login_required
def import_csv():
    """
    CSV columns: domain,status,ask,cost,sold_price,reg_date,expiry_date,niche_tag,notes
    Only 'domain' is required. Dates accept YYYY-MM-DD.
    """
    if request.method == "POST":
        f = request.files.get("file")
        if not f or not f.filename.lower().endswith(".csv"):
            flash("Upload a .csv file.", "error")
            return redirect(url_for("ui.import_csv"))

        rows = 0
        added = 0
        text = f.read().decode("utf-8", errors="ignore")
        reader = csv.DictReader(text.splitlines())
        for row in reader:
            rows += 1
            domain = normalize_domain(row.get("domain",""))
            if not domain:
                continue
            status = (row.get("status") or "unsold").strip().lower()
            def fnum(k):
                try:
                    return float(row.get(k)) if row.get(k) not in (None,"") else None
                except:
                    return None
            def fdate(k):
                v = row.get(k)
                if not v:
                    return None
                from datetime import datetime
                try:
                    return datetime.fromisoformat(v.strip())
                except:
                    return None

            rec = SalesHistory.query.filter_by(domain=domain).first()
            if not rec:
                rec = SalesHistory(domain=domain)
                db.session.add(rec)
                added += 1

            rec.status = status
            if fnum("ask") is not None: rec.ask = fnum("ask")
            if fnum("cost") is not None: rec.cost = fnum("cost")
            if fnum("sold_price") is not None: rec.sold_price = fnum("sold_price")
            if fdate("reg_date"): rec.reg_date = fdate("reg_date")
            if fdate("expiry_date"): rec.expiry_date = fdate("expiry_date")
            if row.get("niche_tag"): rec.niche_tag = row.get("niche_tag")
            if row.get("notes"): rec.notes = row.get("notes")

        db.session.commit()
        flash(f"Processed {rows} rows, upserted {added}.", "success")
        return redirect(url_for("ui.import_csv"))

    return render_template("import_csv.html")

# ---------- SITE BUILDER & EXPORT ----------

from ..sitebuilder.builder import build_site, pack_flippa

@ui_bp.route("/builder", methods=["GET","POST"])
@login_required
def builder():
    if request.method == "POST":
        domain = normalize_domain(request.form.get("domain") or "")
        model = (request.form.get("model") or "affiliate").strip().lower()
        
        # Validate inputs
        if not domain:
            flash("Enter a valid domain (e.g., example.com).", "error")
            return redirect(url_for("ui.builder"))
        
        valid_models = {"affiliate", "leadgen", "saas", "ecommerce", "ads"}
        if model not in valid_models:
            flash(f"Model must be one of: {', '.join(valid_models)}.", "error")
            return redirect(url_for("ui.builder"))
            
        try:
            ctx = {
                "title": request.form.get("title") or domain,
                "tagline": request.form.get("tagline") or "Fast, simple, monetizable.",
                "affiliate_links": [
                    {"text": request.form.get("aff_text1"), "url": request.form.get("aff_url1")},
                    {"text": request.form.get("aff_text2"), "url": request.form.get("aff_url2")},
                ] if model == "affiliate" else [],
                "lead_form_action": request.form.get("lead_form_action") or "#",
                "lead_fields": [f.strip() for f in (request.form.get("lead_fields") or "name,email").split(",")],
                "saas_cta_url": request.form.get("saas_cta_url") or "#",
                "products": [],  # Initialize empty, handle products separately
                "adsense_slot": request.form.get("adsense_slot") or "YOUR-ADSENSE-SLOT",
                "newsletter_action": request.form.get("newsletter_action") or "#",
                "notes": request.form.get("notes") or "",
            }
            
            # Handle ecommerce products with error handling
            if model == "ecommerce":
                products = []
                try:
                    if request.form.get("prod_name1"):
                        price1 = float(request.form.get("prod_price1") or 0)
                        products.append({"name": request.form.get("prod_name1"), "price": price1, "url": request.form.get("prod_url1") or "#"})
                    if request.form.get("prod_name2"):
                        price2 = float(request.form.get("prod_price2") or 0)
                        products.append({"name": request.form.get("prod_name2"), "price": price2, "url": request.form.get("prod_url2") or "#"})
                except ValueError:
                    flash("Product prices must be numeric.", "error")
                    return redirect(url_for("ui.builder"))
                ctx["products"] = products
            
            site_dir = build_site(domain, model, ctx)
            flash(f"Built site at {site_dir}", "success")
            return redirect(url_for("ui.builder"))
        except Exception as e:
            flash(f"Error building site: {str(e)}", "error")
            return redirect(url_for("ui.builder"))
    return render_template("builder.html")

@ui_bp.route("/export/pack", methods=["POST"])
@login_required
def export_pack():
    domain = (request.form.get("domain") or "").strip().lower()
    if not domain:
        flash("Domain required.", "error")
        return redirect(url_for("ui.builder"))

    rows = _load_sales_json()
    bl = _load_backlinks_csv()
    inv = merge_backlink_metrics([r for r in rows if (r.get("domain") or "").lower() == domain], bl)
    valuation = None
    if inv:
        r = inv[0]
        valuation = {
            "domain": domain,
            "pred_price": predict_price(r),
            "prob": sale_probability(r),
            "suggest_ask": max(float(r.get("ask") or 0.0), predict_price(r)),
        }

    zpath = pack_flippa(domain, valuation=valuation)
    return send_file(zpath, as_attachment=True, download_name=zpath.name, mimetype="application/zip")
