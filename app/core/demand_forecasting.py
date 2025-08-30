# app/core/demand_forecasting.py
"""
Demand forecasting based on search trends, market indicators, and external data.
Predicts future demand for domains and niches.
"""

from __future__ import annotations
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime, timedelta
from collections import defaultdict
from statistics import mean, median, stdev
import math
import requests
from dataclasses import dataclass

@dataclass
class TrendData:
    """Represents trend data for a keyword or niche."""
    keyword: str
    search_volume: int
    trend_direction: str  # 'increasing', 'decreasing', 'stable'
    trend_strength: float  # 0-1 scale
    seasonality_factor: float
    competition_level: str  # 'low', 'medium', 'high'

class DemandForecaster:
    """Forecasts demand for domains based on various market signals."""
    
    def __init__(self):
        self.trend_cache = {}
        self.niche_patterns = {
            "ai": {"growth_rate": 0.25, "volatility": 0.3},
            "crypto": {"growth_rate": 0.15, "volatility": 0.8},
            "saas": {"growth_rate": 0.12, "volatility": 0.2},
            "health": {"growth_rate": 0.08, "volatility": 0.15},
            "ecommerce": {"growth_rate": 0.10, "volatility": 0.25},
            "finance": {"growth_rate": 0.06, "volatility": 0.3},
            "education": {"growth_rate": 0.07, "volatility": 0.2}
        }
    
    def forecast_demand(self, domain: str, months_ahead: int = 12) -> Dict[str, Any]:
        """Comprehensive demand forecast for a domain."""
        
        # Extract keywords and niche
        keywords = self._extract_domain_keywords(domain)
        primary_niche = self._identify_primary_niche(domain, keywords)
        
        # Analyze current trends
        trend_analysis = self._analyze_keyword_trends(keywords)
        
        # Market signal analysis
        market_signals = self._analyze_market_signals(primary_niche)
        
        # Generate forecast
        forecast = self._generate_demand_forecast(
            domain, primary_niche, trend_analysis, market_signals, months_ahead
        )
        
        # Risk assessment
        demand_risk = self._assess_demand_risk(trend_analysis, market_signals)
        
        return {
            "domain": domain,
            "primary_niche": primary_niche,
            "forecast_period": months_ahead,
            "keywords_analyzed": keywords,
            "trend_analysis": trend_analysis,
            "market_signals": market_signals,
            "demand_forecast": forecast,
            "risk_assessment": demand_risk,
            "recommendations": self._generate_demand_recommendations(
                forecast, demand_risk, primary_niche
            )
        }
    
    def forecast_niche_demand(self, niche: str, months_ahead: int = 12) -> Dict[str, Any]:
        """Forecast demand for an entire niche/industry."""
        
        if niche not in self.niche_patterns:
            return {"error": f"Niche '{niche}' not supported for forecasting"}
        
        pattern = self.niche_patterns[niche]
        
        # Historical baseline (simulated)
        current_demand_index = 100  # Base index
        
        # Generate monthly forecasts
        monthly_forecasts = []
        cumulative_growth = 1.0
        
        for month in range(1, months_ahead + 1):
            # Apply growth rate with seasonality and volatility
            monthly_growth = pattern["growth_rate"] / 12  # Convert annual to monthly
            
            # Add seasonality (simplified sinusoidal pattern)
            seasonality = 1.0 + 0.1 * math.sin((month - 1) * 2 * math.pi / 12)
            
            # Add some volatility/noise
            volatility_factor = 1.0 + (pattern["volatility"] * 0.1 * math.sin(month * 0.5))
            
            cumulative_growth *= (1 + monthly_growth) * seasonality * volatility_factor
            
            forecast_value = current_demand_index * cumulative_growth
            
            monthly_forecasts.append({
                "month": month,
                "demand_index": round(forecast_value, 1),
                "growth_rate": round((cumulative_growth - 1) * 100, 2),
                "confidence": max(0.5, 1.0 - (month * 0.05))  # Confidence decreases over time
            })
        
        # Calculate overall trend
        final_index = monthly_forecasts[-1]["demand_index"]
        overall_growth = (final_index - current_demand_index) / current_demand_index
        
        trend_classification = self._classify_demand_trend(overall_growth)
        
        return {
            "niche": niche,
            "forecast_period": months_ahead,
            "current_demand_index": current_demand_index,
            "forecasted_final_index": final_index,
            "overall_growth": round(overall_growth * 100, 2),
            "trend_classification": trend_classification,
            "monthly_forecasts": monthly_forecasts,
            "growth_pattern": pattern,
            "key_insights": self._generate_niche_insights(niche, overall_growth, pattern)
        }
    
    def _extract_domain_keywords(self, domain: str) -> List[str]:
        """Extract meaningful keywords from domain name."""
        domain_name = domain.split(".")[0].lower()
        
        # Remove common separators
        domain_name = domain_name.replace("-", " ").replace("_", " ")
        
        # Split into potential keywords
        words = domain_name.split()
        
        # Filter out very short or common words
        stop_words = {"the", "and", "or", "for", "to", "in", "on", "at", "by"}
        keywords = [word for word in words if len(word) > 2 and word not in stop_words]
        
        # Add whole domain name if it's a single word
        if not keywords and len(domain_name) > 3:
            keywords = [domain_name]
        
        return keywords[:5]  # Limit to top 5 keywords
    
    def _identify_primary_niche(self, domain: str, keywords: List[str]) -> str:
        """Identify the primary niche/industry for the domain."""
        domain_lower = domain.lower()
        
        # Keyword-based niche detection
        niche_keywords = {
            "ai": ["ai", "artificial", "intelligence", "machine", "learning", "neural", "bot"],
            "crypto": ["crypto", "bitcoin", "blockchain", "nft", "defi", "token", "coin"],
            "saas": ["app", "software", "tool", "platform", "api", "cloud", "service"],
            "health": ["health", "medical", "doctor", "wellness", "fitness", "care"],
            "ecommerce": ["shop", "store", "buy", "sell", "market", "retail", "commerce"],
            "finance": ["finance", "bank", "loan", "invest", "money", "credit", "trading"],
            "education": ["learn", "education", "course", "school", "training", "teach"]
        }
        
        niche_scores = {}
        all_text = " ".join([domain_lower] + keywords)
        
        for niche, niche_words in niche_keywords.items():
            score = sum(1 for word in niche_words if word in all_text)
            if score > 0:
                niche_scores[niche] = score
        
        if niche_scores:
            return max(niche_scores.items(), key=lambda x: x[1])[0]
        else:
            return "general"
    
    def _analyze_keyword_trends(self, keywords: List[str]) -> Dict[str, Any]:
        """Analyze trends for domain keywords (simulated analysis)."""
        
        # In a real implementation, this would connect to:
        # - Google Trends API
        # - SEMrush API
        # - Ahrefs API
        # - Social media trend APIs
        
        # Simulated trend data
        trends = {}
        overall_trend_score = 0
        
        for keyword in keywords:
            # Simulate trend data based on keyword characteristics
            trend_data = self._simulate_keyword_trend(keyword)
            trends[keyword] = trend_data
            overall_trend_score += trend_data["trend_score"]
        
        if keywords:
            overall_trend_score /= len(keywords)
        
        # Classify overall trend
        if overall_trend_score > 0.6:
            overall_direction = "strongly_increasing"
        elif overall_trend_score > 0.2:
            overall_direction = "increasing"
        elif overall_trend_score > -0.2:
            overall_direction = "stable"
        elif overall_trend_score > -0.6:
            overall_direction = "decreasing"
        else:
            overall_direction = "strongly_decreasing"
        
        return {
            "keyword_trends": trends,
            "overall_trend_score": round(overall_trend_score, 3),
            "overall_direction": overall_direction,
            "high_growth_keywords": [
                k for k, v in trends.items() 
                if v["trend_score"] > 0.5
            ],
            "declining_keywords": [
                k for k, v in trends.items() 
                if v["trend_score"] < -0.3
            ]
        }
    
    def _simulate_keyword_trend(self, keyword: str) -> Dict[str, Any]:
        """Simulate trend data for a keyword (placeholder for real API calls)."""
        
        # Trending keywords (simplified simulation)
        trending_terms = {
            "ai": 0.8, "artificial": 0.7, "crypto": 0.4, "nft": -0.2,
            "saas": 0.6, "cloud": 0.5, "app": 0.3, "digital": 0.2,
            "health": 0.4, "wellness": 0.6, "finance": 0.1, "invest": 0.3,
            "ecommerce": 0.2, "shop": 0.1, "education": 0.3, "learn": 0.4
        }
        
        # Base trend score
        trend_score = trending_terms.get(keyword.lower(), 0.0)
        
        # Add some randomness based on keyword length and characteristics
        keyword_factor = min(0.2, len(keyword) / 20)  # Longer keywords slightly less trendy
        trend_score += keyword_factor
        
        # Simulate search volume (log scale)
        base_volume = max(100, len(keyword) * 1000)
        if trend_score > 0.5:
            search_volume = int(base_volume * (2 + trend_score))
        else:
            search_volume = int(base_volume * max(0.5, 1 + trend_score))
        
        # Competition level
        if search_volume > 10000:
            competition = "high"
        elif search_volume > 2000:
            competition = "medium"
        else:
            competition = "low"
        
        return {
            "trend_score": round(trend_score, 3),
            "search_volume": search_volume,
            "competition": competition,
            "seasonality": round(abs(trend_score) * 0.3, 2)  # Higher trend = more seasonal
        }
    
    def _analyze_market_signals(self, niche: str) -> Dict[str, Any]:
        """Analyze external market signals for demand forecasting."""
        
        # Simulated market signals (in production, would use real data sources)
        market_indicators = {
            "venture_capital_investment": self._get_vc_investment_trend(niche),
            "job_market_growth": self._get_job_market_trend(niche),
            "social_media_sentiment": self._get_social_sentiment(niche),
            "regulatory_environment": self._get_regulatory_outlook(niche),
            "technology_adoption": self._get_tech_adoption_rate(niche)
        }
        
        # Calculate composite market signal
        signal_weights = {
            "venture_capital_investment": 0.25,
            "job_market_growth": 0.20,
            "social_media_sentiment": 0.20,
            "regulatory_environment": 0.15,
            "technology_adoption": 0.20
        }
        
        composite_score = sum(
            indicator["score"] * signal_weights[signal] 
            for signal, indicator in market_indicators.items()
        )
        
        return {
            "composite_signal_score": round(composite_score, 3),
            "individual_signals": market_indicators,
            "signal_strength": "strong" if abs(composite_score) > 0.6 else 
                            "moderate" if abs(composite_score) > 0.3 else "weak",
            "signal_direction": "positive" if composite_score > 0.1 else 
                             "negative" if composite_score < -0.1 else "neutral"
        }
    
    def _get_vc_investment_trend(self, niche: str) -> Dict[str, Any]:
        """Simulate VC investment trend for niche."""
        vc_trends = {
            "ai": {"score": 0.8, "description": "Heavy VC investment in AI startups"},
            "crypto": {"score": -0.2, "description": "Reduced VC interest after market downturn"},
            "saas": {"score": 0.6, "description": "Steady VC investment in B2B SaaS"},
            "health": {"score": 0.5, "description": "Growing healthtech investments"},
            "ecommerce": {"score": 0.2, "description": "Mature market with selective investments"},
            "finance": {"score": 0.4, "description": "Fintech remains attractive to investors"},
            "education": {"score": 0.3, "description": "EdTech seeing moderate investment"}
        }
        return vc_trends.get(niche, {"score": 0.0, "description": "No specific VC trend data"})
    
    def _get_job_market_trend(self, niche: str) -> Dict[str, Any]:
        """Simulate job market trend for niche."""
        job_trends = {
            "ai": {"score": 0.9, "description": "Explosive growth in AI job postings"},
            "crypto": {"score": 0.1, "description": "Crypto job market stabilizing"},
            "saas": {"score": 0.7, "description": "Strong demand for SaaS professionals"},
            "health": {"score": 0.6, "description": "Healthcare digitization driving job growth"},
            "ecommerce": {"score": 0.3, "description": "E-commerce jobs growing steadily"},
            "finance": {"score": 0.4, "description": "Digital transformation in finance"},
            "education": {"score": 0.5, "description": "Online education growth creating jobs"}
        }
        return job_trends.get(niche, {"score": 0.0, "description": "No specific job market data"})
    
    def _get_social_sentiment(self, niche: str) -> Dict[str, Any]:
        """Simulate social media sentiment for niche."""
        sentiment_data = {
            "ai": {"score": 0.7, "description": "High positive sentiment around AI capabilities"},
            "crypto": {"score": -0.1, "description": "Mixed sentiment after market volatility"},
            "saas": {"score": 0.5, "description": "Positive sentiment for productivity tools"},
            "health": {"score": 0.8, "description": "Very positive health and wellness sentiment"},
            "ecommerce": {"score": 0.3, "description": "Neutral to positive e-commerce sentiment"},
            "finance": {"score": 0.2, "description": "Cautious optimism in financial services"},
            "education": {"score": 0.6, "description": "Positive sentiment for online learning"}
        }
        return sentiment_data.get(niche, {"score": 0.0, "description": "No sentiment data available"})
    
    def _get_regulatory_outlook(self, niche: str) -> Dict[str, Any]:
        """Simulate regulatory environment outlook for niche."""
        regulatory_outlook = {
            "ai": {"score": -0.2, "description": "Increasing AI regulation creating uncertainty"},
            "crypto": {"score": -0.4, "description": "Heavy regulatory scrutiny ongoing"},
            "saas": {"score": 0.1, "description": "Generally favorable regulatory environment"},
            "health": {"score": 0.3, "description": "Supportive regulations for digital health"},
            "ecommerce": {"score": 0.2, "description": "Stable regulatory environment"},
            "finance": {"score": 0.0, "description": "Balanced regulatory approach"},
            "education": {"score": 0.4, "description": "Government support for digital education"}
        }
        return regulatory_outlook.get(niche, {"score": 0.0, "description": "No regulatory data"})
    
    def _get_tech_adoption_rate(self, niche: str) -> Dict[str, Any]:
        """Simulate technology adoption rate for niche."""
        adoption_rates = {
            "ai": {"score": 0.8, "description": "Rapid AI adoption across industries"},
            "crypto": {"score": 0.3, "description": "Steady but cautious crypto adoption"},
            "saas": {"score": 0.9, "description": "High SaaS adoption rate continues"},
            "health": {"score": 0.6, "description": "Accelerating digital health adoption"},
            "ecommerce": {"score": 0.7, "description": "E-commerce adoption remains strong"},
            "finance": {"score": 0.5, "description": "Digital finance adoption growing"},
            "education": {"score": 0.6, "description": "Online education adoption increasing"}
        }
        return adoption_rates.get(niche, {"score": 0.0, "description": "No adoption data"})
    
    def _generate_demand_forecast(self, domain: str, niche: str, 
                                trend_analysis: Dict[str, Any], 
                                market_signals: Dict[str, Any],
                                months: int) -> Dict[str, Any]:
        """Generate the actual demand forecast."""
        
        # Base demand score
        base_demand = 50  # Scale of 0-100
        
        # Adjust for trend analysis
        trend_adjustment = trend_analysis["overall_trend_score"] * 30
        
        # Adjust for market signals
        market_adjustment = market_signals["composite_signal_score"] * 20
        
        # Current demand score
        current_demand = max(0, min(100, base_demand + trend_adjustment + market_adjustment))
        
        # Generate monthly forecasts
        monthly_forecasts = []
        niche_pattern = self.niche_patterns.get(niche, {"growth_rate": 0.05, "volatility": 0.3})
        
        for month in range(1, months + 1):
            # Apply growth/decline
            monthly_change_rate = (trend_adjustment + market_adjustment) / 100 / 12
            
            # Add seasonality (simplified)
            seasonal_factor = 1.0 + 0.1 * math.sin((month - 1) * 2 * math.pi / 12)
            
            # Apply changes
            demand_score = current_demand * (1 + monthly_change_rate * month) * seasonal_factor
            demand_score = max(0, min(100, demand_score))
            
            # Confidence decreases over time
            confidence = max(0.3, 1.0 - (month * 0.06))
            
            monthly_forecasts.append({
                "month": month,
                "demand_score": round(demand_score, 1),
                "confidence": round(confidence, 2),
                "trend": "increasing" if demand_score > current_demand else 
                        "decreasing" if demand_score < current_demand else "stable"
            })
        
        return {
            "current_demand_score": round(current_demand, 1),
            "forecast_final_score": round(monthly_forecasts[-1]["demand_score"], 1),
            "expected_change": round(monthly_forecasts[-1]["demand_score"] - current_demand, 1),
            "monthly_forecasts": monthly_forecasts,
            "primary_drivers": self._identify_demand_drivers(trend_analysis, market_signals)
        }
    
    def _identify_demand_drivers(self, trend_analysis: Dict[str, Any], 
                               market_signals: Dict[str, Any]) -> List[str]:
        """Identify primary drivers of demand changes."""
        drivers = []
        
        # Trend-based drivers
        if trend_analysis["overall_trend_score"] > 0.5:
            drivers.append("Strong positive keyword trends")
        elif trend_analysis["overall_trend_score"] < -0.3:
            drivers.append("Declining keyword interest")
        
        # Market signal drivers
        signals = market_signals["individual_signals"]
        for signal, data in signals.items():
            if abs(data["score"]) > 0.5:
                direction = "positive" if data["score"] > 0 else "negative"
                drivers.append(f"{direction.title()} {signal.replace('_', ' ')}")
        
        if not drivers:
            drivers.append("Market conditions remain stable")
        
        return drivers
    
    def _assess_demand_risk(self, trend_analysis: Dict[str, Any], 
                          market_signals: Dict[str, Any]) -> Dict[str, Any]:
        """Assess risks to demand forecast."""
        
        risk_factors = []
        overall_risk = 0.0
        
        # Trend volatility risk
        if len(trend_analysis.get("declining_keywords", [])) > 0:
            risk_factors.append("Some keywords showing declining interest")
            overall_risk += 0.2
        
        # Market signal risks
        signals = market_signals["individual_signals"]
        negative_signals = [s for s, data in signals.items() if data["score"] < -0.3]
        
        if negative_signals:
            risk_factors.append(f"Negative market signals: {', '.join(negative_signals)}")
            overall_risk += len(negative_signals) * 0.15
        
        # Regulatory risk
        reg_score = signals.get("regulatory_environment", {}).get("score", 0)
        if reg_score < -0.3:
            risk_factors.append("Regulatory headwinds")
            overall_risk += 0.3
        
        # Competition risk
        high_comp_keywords = [
            k for k, v in trend_analysis["keyword_trends"].items()
            if v.get("competition") == "high"
        ]
        if len(high_comp_keywords) > len(trend_analysis["keyword_trends"]) / 2:
            risk_factors.append("High competition in key keywords")
            overall_risk += 0.2
        
        # Classify risk level
        if overall_risk < 0.3:
            risk_level = "LOW"
        elif overall_risk < 0.6:
            risk_level = "MODERATE"
        else:
            risk_level = "HIGH"
        
        return {
            "overall_risk_score": round(min(1.0, overall_risk), 3),
            "risk_level": risk_level,
            "risk_factors": risk_factors,
            "mitigation_strategies": self._generate_risk_mitigation(risk_factors)
        }
    
    def _generate_risk_mitigation(self, risk_factors: List[str]) -> List[str]:
        """Generate risk mitigation strategies."""
        strategies = []
        
        for factor in risk_factors:
            if "declining" in factor.lower():
                strategies.append("Monitor trend reversals and pivot keywords if necessary")
            elif "regulatory" in factor.lower():
                strategies.append("Stay informed on regulatory changes and adapt strategy")
            elif "competition" in factor.lower():
                strategies.append("Focus on long-tail keywords and niche differentiation")
            elif "negative market" in factor.lower():
                strategies.append("Diversify across multiple niches to reduce concentration risk")
        
        if not strategies:
            strategies.append("Continue monitoring market conditions for early warning signs")
        
        return strategies
    
    def _classify_demand_trend(self, growth_rate: float) -> str:
        """Classify demand trend based on growth rate."""
        if growth_rate > 0.3:
            return "high_growth"
        elif growth_rate > 0.1:
            return "moderate_growth"
        elif growth_rate > -0.1:
            return "stable"
        elif growth_rate > -0.3:
            return "moderate_decline"
        else:
            return "strong_decline"
    
    def _generate_niche_insights(self, niche: str, growth_rate: float, 
                               pattern: Dict[str, Any]) -> List[str]:
        """Generate insights for niche demand forecast."""
        insights = []
        
        # Growth insights
        if growth_rate > 0.2:
            insights.append(f"{niche.title()} shows strong growth potential over forecast period")
        elif growth_rate > 0.05:
            insights.append(f"{niche.title()} expected to grow steadily")
        elif growth_rate < -0.1:
            insights.append(f"{niche.title()} facing headwinds with declining demand")
        
        # Volatility insights
        volatility = pattern["volatility"]
        if volatility > 0.5:
            insights.append(f"High volatility expected - demand may fluctuate significantly")
        elif volatility < 0.2:
            insights.append(f"Low volatility - relatively stable demand patterns expected")
        
        # Strategic insights
        if niche == "ai" and growth_rate > 0.15:
            insights.append("AI domain demand driven by enterprise adoption and innovation")
        elif niche == "crypto" and volatility > 0.6:
            insights.append("Crypto domain values likely to follow broader market sentiment")
        elif niche == "saas" and growth_rate > 0.1:
            insights.append("SaaS domains benefit from continued digital transformation")
        
        return insights
    
    def _generate_demand_recommendations(self, forecast: Dict[str, Any], 
                                       risk_assessment: Dict[str, Any],
                                       niche: str) -> List[str]:
        """Generate actionable recommendations based on demand forecast."""
        recommendations = []
        
        current_score = forecast["current_demand_score"]
        final_score = forecast["forecast_final_score"]
        change = final_score - current_score
        
        # Growth-based recommendations
        if change > 10:
            recommendations.append("STRONG BUY SIGNAL: Consider aggressive acquisition strategy")
            recommendations.append("Focus on premium domains in this niche for maximum upside")
        elif change > 5:
            recommendations.append("MODERATE BUY: Good opportunity for selective acquisitions")
        elif change < -10:
            recommendations.append("SELL SIGNAL: Consider liquidating positions in this niche")
        elif change < -5:
            recommendations.append("CAUTION: Hold existing positions, avoid new acquisitions")
        
        # Risk-based recommendations
        risk_level = risk_assessment["risk_level"]
        if risk_level == "HIGH":
            recommendations.append("HIGH RISK: Use smaller position sizes and diversify")
        elif risk_level == "MODERATE":
            recommendations.append("MODERATE RISK: Maintain balanced exposure with monitoring")
        
        # Timing recommendations
        if niche in ["ai", "saas"] and change > 5:
            recommendations.append("Act quickly - high-growth niches see rapid price appreciation")
        elif current_score < 40 and change > 0:
            recommendations.append("Early-stage opportunity - consider contrarian positions")
        
        # Niche-specific recommendations
        if niche == "crypto" and risk_level == "HIGH":
            recommendations.append("Crypto domains require active monitoring due to volatility")
        elif niche == "health" and change > 0:
            recommendations.append("Healthcare domains benefit from demographic trends")
        
        return recommendations