# app/core/valuation.py
"""
Valuation + sale probability.

predict_price: hybrid of market baseline + quality score
sale_probability: simple likelihood given features
tag_business_model: keyword-based niche tagging
"""

from __future__ import annotations
from typing import Dict, Any
import tldextract

_PREMIUM_TLDS = {"com":1.0,"io":0.9,"ai":0.95,"co":0.8,"net":0.75,"org":0.75}

def _length_quality(domain: str) -> float:
    base = domain.split(".")[0].replace("-", "")
    return max(0.0, 1.0 - min(len(base), 20)/20.0)

def _tld_quality(domain: str) -> float:
    tld = domain.split(".")[-1]
    return _PREMIUM_TLDS.get(tld, 0.5)

def market_baseline(domain: str) -> float:
    tld = domain.split(".")[-1]
    base = {"com":220,"io":180,"ai":260,"co":140,"net":120,"org":120}.get(tld, 90)
    return float(base)

def predict_price(row: Dict[str, Any]) -> float:
    dom = row["domain"]
    base = market_baseline(dom)
    length_q = _length_quality(dom)
    tld_q = _tld_quality(dom)
    dr = float(row.get("dr") or 0.0)
    da = float(row.get("da") or 0.0)
    rd = float(row.get("ref_domains") or 0.0)
    spam = float(row.get("spam_pct") or 0.0)

    authority = min(1.0, (dr+da)/160.0) + min(0.5, rd/600.0)
    quality = 0.25*length_q + 0.25*tld_q + 0.50*min(1.0, authority)
    price = base * (0.75 + 1.0*quality)
    if spam > 10:
        price *= 0.85
    return round(max(price, 50.0), 2)

def sale_probability(row: Dict[str, Any]) -> float:
    dom = row["domain"]
    length_q = _length_quality(dom)
    tld_q = _tld_quality(dom)
    dr = float(row.get("dr") or 0.0)
    da = float(row.get("da") or 0.0)
    rd = float(row.get("ref_domains") or 0.0)
    spam = float(row.get("spam_pct") or 0.0)

    quality = 0.30*length_q + 0.30*tld_q + 0.25*min(1.0,(dr+da)/160.0) + 0.15*min(1.0, rd/500.0)
    prob = 0.18 + 0.65*quality
    if spam > 10:
        prob *= 0.85
    return round(min(max(prob, 0.01), 0.95), 3)

def tag_business_model(domain: str) -> str:
    base = domain.split(".")[0].replace("-","").lower()
    tags = {
        "affiliate": ["best","reviews","deal","deals","top","vs","guide","finder"],
        "lead-gen": ["quote","agent","broker","loan","mortgage","insurance","lawyer","plumber","realtor","realestate"],
        "ads": ["news","daily","blog","buzz","trends"],
        "saas": ["app","tool","api","cloud","ai","bot","crm","cms"],
        "ecommerce": ["shop","store","mart","cart"]
    }
    for tag, cues in tags.items():
        if any(c in base for c in cues):
            return tag
    return "affiliate"
