# app/core/metrics.py
from __future__ import annotations
from typing import Dict, Any, List
from datetime import datetime, timedelta
from ..models.sales_history import SalesHistory
from .valuation import predict_price, sale_probability
from .domains import normalize_domain

def last_n_days_revenue(n: int = 30) -> float:
    since = datetime.utcnow() - timedelta(days=n)
    q = SalesHistory.query.filter(
        SalesHistory.status == "sold",
        SalesHistory.date >= since,
        SalesHistory.sold_price.isnot(None)
    )
    return float(sum((r.sold_price or 0.0) for r in q.all()))

def inventory_snapshot() -> Dict[str, Any]:
    q = SalesHistory.query
    total = q.count()
    sold = q.filter(SalesHistory.status == "sold").count()
    listed = q.filter(SalesHistory.status.in_(("unsold","listed"))).count()

    inv_rows = q.filter(SalesHistory.status.in_(("unsold","listed"))).all()
    valuations: List[float] = []
    ev_total = 0.0
    for r in inv_rows:
        row = r.to_dict()
        row["domain"] = normalize_domain(row.get("domain",""))
        p = predict_price(row)
        qprob = sale_probability(row)
        valuations.append(p)
        ev_total += p * qprob

    avg_val = round(sum(valuations)/len(valuations),2) if valuations else 0.0
    return {
        "total": total,
        "sold": sold,
        "listed": listed,
        "avg_predicted_value": avg_val,
        "portfolio_ev": round(ev_total, 2),
        "last7_revenue": round(last_n_days_revenue(7), 2),
        "last30_revenue": round(last_n_days_revenue(30), 2),
    }
