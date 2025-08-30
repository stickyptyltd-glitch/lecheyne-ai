from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app.models.sales_history import SalesHistory
from app.models.domain import Domain
from app.models import db
from app.core.valuation import predict_price, sale_probability

valuation_bp = Blueprint("valuation", __name__, url_prefix="/valuation")

@valuation_bp.get("/")
@login_required
def valuation_page():
    return render_template("ui/valuation.html")

@valuation_bp.post("/api/estimate")
@login_required
def api_estimate():
    payload = request.get_json(force=True, silent=True) or {}
    domain = (payload.get("domain") or "").strip().lower()
    if not domain:
        return jsonify({"error": "domain is required"}), 400

    # Use existing valuation logic
    row = {"domain": domain}
    estimate = predict_price(row)
    probability = sale_probability(row)
    
    # Get historical sales for TLD context
    tld = domain.split(".")[-1] if "." in domain else ""
    recent_sales = SalesHistory.query.filter(
        SalesHistory.domain.contains(f".{tld}"),
        SalesHistory.status == "sold",
        SalesHistory.sold_price.isnot(None)
    ).limit(20).all()
    
    avg_sale_price = 0
    if recent_sales:
        avg_sale_price = sum(s.sold_price for s in recent_sales) / len(recent_sales)

    return jsonify({
        "domain": domain,
        "estimate": estimate,
        "probability": probability,
        "tld_avg": round(avg_sale_price, 2) if avg_sale_price else None,
        "sample_size": len(recent_sales)
    })
