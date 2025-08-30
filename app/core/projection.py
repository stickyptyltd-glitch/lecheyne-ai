# app/core/projections.py
"""
Portfolio-level projections.

project_profit:
  - Uses current unsold inventory valuations (from valuation.predict_price)
  - Weighs by sale_probability over a horizon (months)
  - Adjusts by your historical hit-rate from sales_history table (if available)
"""

from __future__ import annotations
from typing import List, Dict, Any

def historical_hit_rate(sales_rows: List[Dict[str, Any]]) -> float:
    """Estimate avg sale rate from historical rows with status 'sold' vs listed."""
    sold = sum(1 for r in sales_rows if (r.get("status") == "sold"))
    listed = sum(1 for r in sales_rows if (r.get("status") in ("unsold","listed")))
    denom = sold + listed if (sold + listed) > 0 else 1
    base = sold / denom
    return max(0.05, min(base, 0.9))

def project_profit(inventory: List[Dict[str, Any]], sales_rows: List[Dict[str, Any]], months: int = 6) -> Dict[str, Any]:
    from .valuation import predict_price, sale_probability
    hr = historical_hit_rate(sales_rows)
    horizon_factor = min(1.0, months/12.0)  # cap at 12 months

    total_ev = 0.0
    details = []
    for row in inventory:
        p = predict_price(row)
        q = sale_probability(row)
        adj_prob = q * (0.7 + 0.6*hr) * horizon_factor
        ev = p * adj_prob
        details.append({"domain": row["domain"], "pred_price": p, "prob": round(adj_prob,3), "ev": round(ev,2)})
        total_ev += ev

    return {
        "months": months,
        "hit_rate": round(hr,3),
        "expected_value": round(total_ev, 2),
        "items": details
    }
