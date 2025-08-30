# app/sitebuilder/builder.py
from __future__ import annotations
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape
import json
import shutil

ROOT = Path(__file__).resolve().parents[2]
TPL_DIR = Path(__file__).resolve().parent / "templates"
SITES_DIR = ROOT / "sites"
DIST_DIR = ROOT / "dist"

env = Environment(
    loader=FileSystemLoader(str(TPL_DIR)),
    autoescape=select_autoescape(["html", "xml"])
)

def build_site(domain: str, model: str, context: dict | None = None) -> Path:
    """
    Build a static landing for the given domain and business model.
    model ∈ {"affiliate","leadgen","saas","ecommerce","ads"}
    """
    context = context or {}
    site_dir = SITES_DIR / domain
    site_dir.mkdir(parents=True, exist_ok=True)

    # template structure: templates/<model>/index.html.j2 and assets
    t_model = model.lower().strip()
    tpl_path = f"{t_model}/index.html.j2"
    template = env.get_template(tpl_path)

    ctx = {
        "domain": domain,
        "title": context.get("title") or domain,
        "tagline": context.get("tagline") or "A clean, fast landing that converts.",
        "affiliate_links": context.get("affiliate_links") or [],  # list of {"text","url"}
        "lead_form_action": context.get("lead_form_action") or "#",
        "lead_fields": context.get("lead_fields") or ["name", "email"],
        "saas_cta_url": context.get("saas_cta_url") or "#",
        "products": context.get("products") or [],  # list of {"name","price","url"}
        "adsense_slot": context.get("adsense_slot") or "YOUR-ADSENSE-SLOT",
        "newsletter_action": context.get("newsletter_action") or "#",
        "notes": context.get("notes") or "",
    }

    html = template.render(**ctx)
    (site_dir / "index.html").write_text(html, encoding="utf-8")

    # Copy shared assets if present
    shared = TPL_DIR / "_assets"
    if shared.exists():
        for p in shared.rglob("*"):
            if p.is_file():
                rel = p.relative_to(TPL_DIR / "_assets")
                dst = site_dir / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dst)

    # Save build context
    (site_dir / "build.json").write_text(json.dumps({"model": t_model, **ctx}, indent=2), encoding="utf-8")
    return site_dir

def pack_flippa(domain: str, valuation: dict | None = None) -> Path:
    """
    Package a site + docs for marketplace listing.
    Produces: dist/flippa_<domain>.zip
    """
    site_dir = SITES_DIR / domain
    if not site_dir.exists():
        raise FileNotFoundError(f"Site not built for {domain}")

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    pack_dir = ROOT / "temp_pack" / domain
    pack_dir.mkdir(parents=True, exist_ok=True)

    # include the site
    shutil.copytree(site_dir, pack_dir / "site", dirs_exist_ok=True)

    # include valuation summary if provided
    if valuation:
        (pack_dir / "valuation.json").write_text(json.dumps(valuation, indent=2), encoding="utf-8")

    # include a quick README for buyers
    (pack_dir / "README.txt").write_text(
        f"{domain}\n\nStatic landing generated for marketplace preview.\n"
        "Open site/index.html to preview. valuation.json includes suggested ask / comps if present.\n",
        encoding="utf-8"
    )

    # zip it
    out = DIST_DIR / f"flippa_{domain}.zip"
    if out.exists():
        out.unlink()
    shutil.make_archive(str(out.with_suffix("")), "zip", pack_dir)
    # cleanup temp
    shutil.rmtree(pack_dir.parent, ignore_errors=True)
    return out
