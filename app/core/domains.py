# app/core/domains.py
"""
Domain sourcing + filtering utilities.

- normalize_domain: lowercase, strip spaces, remove protocol/path
- is_candidate: quick checks on price, tld, backlink metrics
- rank_candidates: score & sort domains by attractiveness
- merge_backlink_metrics: attach CSV metrics to candidate rows
"""

from __future__ import annotations
import re
from dataclasses import dataclass, asdict
from typing import Iterable, List, Dict, Any, Tuple

_ALLOWED_TLDS = {"com","io","ai","co","net","org"}
_BAD_TOKEN_RE = re.compile(r"(free|cheap|porn|adult|casino|viagra|hack|warez|torrent)", re.I)

@dataclass
class Candidate:
    domain: str
    price: float = 0.0
    reg_date: str | None = None
    expiry_date: str | None = None
    niche_tag: str | None = None
    # backlink metrics (optional)
    dr: float | None = None
    da: float | None = None
    ref_domains: float | None = None
    backlinks: float | None = None
    spam_pct: float | None = None
    traffic_est: float | None = None
    # marketplace
    source: str = "manual"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

def normalize_domain(raw: str) -> str:
    if not raw or not isinstance(raw, str):
        return ""
    s = raw.strip().lower()
    s = re.sub(r"^https?://", "", s)
    s = s.split("/")[0]
    # Remove www. prefix
    if s.startswith("www."):
        s = s[4:]
    # Basic domain validation
    if not s or "." not in s or len(s) > 253:
        return ""
    return s

def is_candidate(c: Candidate, max_price: float = 100.0) -> bool:
    """Very fast prefilter; more nuance happens in scoring."""
    if not c.domain or "." not in c.domain:
        return False
    tld = c.domain.split(".")[-1]
    if tld not in _ALLOWED_TLDS:
        return False
    if c.price is not None and c.price > max_price:
        return False
    if _BAD_TOKEN_RE.search(c.domain):
        return False
    return True

def score_row(row: Dict[str, Any]) -> float:
    """
    Heuristic score ∈ [0, 1.6] roughly
    - shorter base better
    - premium tld
    - authority & referring domains
    - penalize spam
    """
    dom = row["domain"]
    base = dom.split(".")[0].replace("-", "")
    length_score = max(0.0, 1.0 - min(len(base), 20) / 20.0)

    tld = dom.split(".")[-1]
    tld_score = {"com":1.0,"io":0.9,"ai":0.9,"co":0.7,"net":0.6,"org":0.6}.get(tld, 0.4)

    dr = float(row.get("dr") or 0.0)
    da = float(row.get("da") or 0.0)
    rd = float(row.get("ref_domains") or 0.0)
    spam = float(row.get("spam_pct") or 0.0)

    authority = min(1.0, (dr+da) / 150.0)
    links = min(1.0, rd / 400.0)

    score = 0.30*length_score + 0.30*tld_score + 0.25*authority + 0.20*links
    if spam and spam > 10:
        score *= 0.85
    return round(score, 4)

def rank_candidates(rows: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    ranked = []
    for r in rows:
        r = dict(r)
        r["score"] = score_row(r)
        ranked.append(r)
    ranked.sort(key=lambda x: x["score"], reverse=True)
    return ranked

def merge_backlink_metrics(rows: List[Dict[str, Any]], metrics_by_domain: Dict[str, Dict[str, float]]) -> List[Dict[str, Any]]:
    out = []
    for r in rows:
        dom = normalize_domain(r.get("domain",""))
        m = metrics_by_domain.get(dom) or {}
        merged = dict(r)
        for k,v in m.items():
            if merged.get(k) in (None, "", 0):
                merged[k] = v
        out.append(merged)
    return out
