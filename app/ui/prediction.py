from flask import Blueprint, render_template, request, jsonify
from datetime import datetime, timedelta
from statistics import median
from app.models.sales_history import SalesHistory
from app.models import db
from app.core.advanced_predictions import MarketTrendAnalyzer, MLValuationModel, RiskAssessment, predict_time_to_sell
from app.core.competitive_analysis import CompetitiveAnalyzer, ROIOptimizer
from app.core.demand_forecasting import DemandForecaster

prediction_bp = Blueprint("prediction", __name__, url_prefix="/prediction")

@prediction_bp.get("/")
def prediction_page():
    return render_template("ui/prediction.html")

@prediction_bp.get("/advanced")
def advanced_prediction_page():
    return render_template("ui/advanced_predictions.html")

@prediction_bp.post("/api/price-forecast")
def api_price_forecast():
    payload = request.get_json(force=True, silent=True) or {}
    tld = (payload.get("tld") or ".com").lower()
    horizon = int(payload.get("months") or 3)

    # Pull monthly medians for last 18 months for the TLD
    end = datetime.utcnow().replace(day=1)
    start = end.replace(month=1) if end.month > 12 else end.replace(year=end.year-1, month=end.month)
    
    # Query using SalesHistory model
    sales_data = SalesHistory.query.filter(
        SalesHistory.domain.contains(tld),
        SalesHistory.status == "sold",
        SalesHistory.sold_price.isnot(None),
        SalesHistory.date >= start,
        SalesHistory.date < end
    ).all()
    
    rows = [(s.date.strftime('%Y-%m-01'), s.sold_price) for s in sales_data]
    # group by month, take median
    by_month = {}
    for month, price in rows:
        by_month.setdefault(month, []).append(price)
    series = sorted(
        [(datetime.strptime(m, "%Y-%m-01"), median(vals)) for m, vals in by_month.items()],
        key=lambda x: x[0]
    )
    if not series:
        # conservative fallback
        baseline = 600.0
        forecast = [{"month": (end + timedelta(days=30*i)).strftime("%Y-%m"), "predicted": baseline} for i in range(1, horizon+1)]
        return jsonify({"tld": tld, "series": [], "forecast": forecast})

    # Simple ETS-like extrapolation: moving average + drift of last 3 points
    last_vals = [v for _, v in series[-6:]]
    avg = sum(last_vals)/len(last_vals)
    drift = 0.0
    if len(series) >= 3:
        drift = (series[-1][1] - series[-3][1]) / 2.0
    forecast = []
    base_date = series[-1][0]
    for i in range(1, horizon+1):
        y = max(0.0, round(avg + drift * i, 2))
        forecast.append({"month": (base_date + timedelta(days=30*i)).strftime("%Y-%m"), "predicted": y})

    return jsonify({
        "tld": tld,
        "series": [{"month": d.strftime("%Y-%m"), "value": v} for d, v in series],
        "forecast": forecast
    })

@prediction_bp.post("/api/advanced-valuation")
def api_advanced_valuation():
    """Advanced ML-based domain valuation."""
    payload = request.get_json(force=True, silent=True) or {}
    domain = payload.get("domain", "")
    
    if not domain:
        return jsonify({"error": "Domain parameter required"}), 400
    
    # Mock domain data (in production, would fetch from database)
    domain_data = {
        "domain": domain,
        "dr": payload.get("dr", 25),
        "da": payload.get("da", 30),
        "ref_domains": payload.get("ref_domains", 150),
        "backlinks": payload.get("backlinks", 800),
        "organic_traffic": payload.get("organic_traffic", 500),
        "spam_pct": payload.get("spam_pct", 5),
        "expired": payload.get("expired", False)
    }
    
    # Initialize ML model (in production, would be pre-trained)
    ml_model = MLValuationModel()
    
    # For demo, return mock prediction (would use trained model)
    prediction = {
        "predicted_value": round(domain_data["dr"] * 15 + domain_data["da"] * 12, 2),
        "confidence_interval": {
            "lower": round((domain_data["dr"] * 15 + domain_data["da"] * 12) * 0.8, 2),
            "upper": round((domain_data["dr"] * 15 + domain_data["da"] * 12) * 1.2, 2)
        },
        "model_confidence": 0.75
    }
    
    return jsonify({
        "domain": domain,
        "ml_prediction": prediction,
        "features_analyzed": list(domain_data.keys()),
        "model_status": "demo_mode"
    })

@prediction_bp.post("/api/market-trends")
def api_market_trends():
    """Analyze market trends and seasonality."""
    payload = request.get_json(force=True, silent=True) or {}
    tld = payload.get("tld", ".com")
    
    analyzer = MarketTrendAnalyzer()
    
    # Mock sales data (in production, would fetch from database)
    mock_sales_data = [
        {"tld": tld, "date": datetime.now() - timedelta(days=30*i), 
         "sold_price": 500 + (i * 20) + (i % 3 * 50)}
        for i in range(12)
    ]
    
    trend_analysis = analyzer.analyze_market_trend(mock_sales_data, tld, months_back=12)
    seasonality = analyzer.detect_seasonality(mock_sales_data, tld)
    
    return jsonify({
        "tld": tld,
        "trend_analysis": trend_analysis,
        "seasonality": seasonality,
        "analysis_date": datetime.now().isoformat()
    })

@prediction_bp.post("/api/competitive-analysis")
def api_competitive_analysis():
    """Perform competitive analysis for a domain."""
    payload = request.get_json(force=True, silent=True) or {}
    target_domain = payload.get("domain", "")
    
    if not target_domain:
        return jsonify({"error": "Domain parameter required"}), 400
    
    analyzer = CompetitiveAnalyzer()
    
    # Mock competitor data (in production, would fetch from database)
    mock_competitors = [
        {"domain": f"competitor{i}.com", "dr": 20+i*5, "da": 25+i*4, 
         "organic_traffic": 1000+i*200, "backlinks": 500+i*100, "ref_domains": 50+i*10}
        for i in range(10)
    ]
    
    analysis = analyzer.analyze_competitive_landscape(target_domain, mock_competitors)
    
    return jsonify({
        "target_domain": target_domain,
        "competitive_analysis": analysis,
        "analysis_timestamp": datetime.now().isoformat()
    })

@prediction_bp.post("/api/risk-assessment")
def api_risk_assessment():
    """Assess investment risk for a domain."""
    payload = request.get_json(force=True, silent=True) or {}
    
    domain_data = {
        "domain": payload.get("domain", ""),
        "dr": payload.get("dr", 25),
        "da": payload.get("da", 30),
        "spam_pct": payload.get("spam_pct", 5),
        "predicted_value": payload.get("predicted_value", 1000),
        "asking_price": payload.get("asking_price", 1200)
    }
    
    market_data = {
        "trend": payload.get("market_trend", "stable")
    }
    
    risk_assessor = RiskAssessment()
    assessment = risk_assessor.assess_domain_risk(domain_data, market_data)
    
    return jsonify({
        "domain": domain_data["domain"],
        "risk_assessment": assessment,
        "assessment_date": datetime.now().isoformat()
    })

@prediction_bp.post("/api/demand-forecast")
def api_demand_forecast():
    """Forecast demand for a domain or niche."""
    payload = request.get_json(force=True, silent=True) or {}
    
    forecaster = DemandForecaster()
    
    if payload.get("domain"):
        domain = payload["domain"]
        months = int(payload.get("months", 12))
        forecast = forecaster.forecast_demand(domain, months)
    elif payload.get("niche"):
        niche = payload["niche"]
        months = int(payload.get("months", 12))
        forecast = forecaster.forecast_niche_demand(niche, months)
    else:
        return jsonify({"error": "Either 'domain' or 'niche' parameter required"}), 400
    
    return jsonify({
        "forecast": forecast,
        "generated_at": datetime.now().isoformat()
    })

@prediction_bp.post("/api/time-to-sell")
def api_time_to_sell():
    """Predict time to sell a domain."""
    payload = request.get_json(force=True, silent=True) or {}
    
    domain_data = {
        "domain": payload.get("domain", ""),
        "dr": payload.get("dr", 25),
        "da": payload.get("da", 30)
    }
    
    market_data = {
        "trend": payload.get("market_trend", "stable")
    }
    
    prediction = predict_time_to_sell(domain_data, market_data)
    
    return jsonify({
        "domain": domain_data["domain"],
        "time_to_sell_prediction": prediction,
        "prediction_date": datetime.now().isoformat()
    })

@prediction_bp.post("/api/roi-optimization")
def api_roi_optimization():
    """Optimize portfolio ROI."""
    payload = request.get_json(force=True, silent=True) or {}
    
    domains = payload.get("domains", [])
    budget = float(payload.get("budget", 10000))
    max_risk = float(payload.get("max_risk", 0.6))
    
    if not domains:
        return jsonify({"error": "Domains array required"}), 400
    
    optimizer = ROIOptimizer()
    optimization = optimizer.optimize_portfolio_roi(domains, budget, max_risk)
    
    return jsonify({
        "optimization_result": optimization,
        "optimization_date": datetime.now().isoformat()
    })
