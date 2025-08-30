import os


def test_core_imports():
    from app.core.domains import normalize_domain, is_candidate, Candidate
    from app.core.valuation import predict_price, sale_probability, tag_business_model

    d = normalize_domain(" https://Example.COM/path ")
    assert d == "example.com"

    cand = Candidate(domain="demo.io", price=150.0, dr=20, da=25, ref_domains=30, spam_pct=3.0)
    assert is_candidate(cand, max_price=200.0) is True

    row = {"domain": "demo.io", "dr": 20, "da": 25, "ref_domains": 30, "spam_pct": 3.0}
    assert predict_price(row) >= 50.0
    assert 0.0 < sale_probability(row) <= 0.95
    assert tag_business_model("bestdeals.com") in {"affiliate", "lead-gen", "ads", "saas", "ecommerce"}


def test_agents_lightweight():
    # Keep this lightweight: don't hit network or DB
    from app.core.agents import SmartContentAgent, RiskAssessmentAgent

    cfg = {"test_mode": True}
    content = SmartContentAgent(cfg).generate_site_content("demo.io", "business", "affiliate")
    assert isinstance(content, dict) and "title" in content

    risk = RiskAssessmentAgent(cfg).assess_domain_risks("demo.io", {"spam_pct": 5, "dr": 20, "da": 25})
    assert 0.0 <= risk.get("overall_risk_score", 0.0) <= 1.0
