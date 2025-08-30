# app/core/advanced_predictions.py
"""
Advanced prediction capabilities for domain reselling.
Includes market trend analysis, seasonality detection, and competitive insights.
"""

from __future__ import annotations
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime, timedelta
from statistics import mean, median, stdev
import math
from collections import defaultdict
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.preprocessing import StandardScaler
import pandas as pd

class MarketTrendAnalyzer:
    """Analyzes market trends and seasonality patterns."""
    
    def __init__(self):
        self.trend_cache = {}
        self.seasonality_cache = {}
    
    def detect_seasonality(self, sales_data: List[Dict[str, Any]], tld: str) -> Dict[str, Any]:
        """Detect seasonal patterns in TLD sales data."""
        if not sales_data:
            return {"has_seasonality": False, "seasonal_factors": {}}
            
        # Group by month
        monthly_data = defaultdict(list)
        for sale in sales_data:
            if sale.get("tld") == tld and sale.get("sold_price"):
                month = sale["date"].month
                monthly_data[month].append(float(sale["sold_price"]))
        
        if len(monthly_data) < 6:  # Need at least 6 months of data
            return {"has_seasonality": False, "seasonal_factors": {}}
        
        # Calculate monthly averages
        monthly_avg = {}
        overall_avg = mean([price for prices in monthly_data.values() for price in prices])
        
        for month, prices in monthly_data.items():
            monthly_avg[month] = mean(prices)
        
        # Calculate seasonal factors (ratio to overall average)
        seasonal_factors = {month: avg / overall_avg for month, avg in monthly_avg.items()}
        
        # Detect if seasonality is significant (coefficient of variation > 0.1)
        factor_values = list(seasonal_factors.values())
        if len(factor_values) > 1:
            cv = stdev(factor_values) / mean(factor_values)
            has_seasonality = cv > 0.1
        else:
            has_seasonality = False
        
        return {
            "has_seasonality": has_seasonality,
            "seasonal_factors": seasonal_factors,
            "coefficient_of_variation": cv if 'cv' in locals() else 0,
            "peak_months": [m for m, f in seasonal_factors.items() if f > 1.1],
            "low_months": [m for m, f in seasonal_factors.items() if f < 0.9]
        }
    
    def analyze_market_trend(self, sales_data: List[Dict[str, Any]], tld: str, 
                           months_back: int = 12) -> Dict[str, Any]:
        """Analyze market trend for a specific TLD."""
        cutoff_date = datetime.now() - timedelta(days=months_back * 30)
        
        # Filter recent sales data
        recent_sales = [
            sale for sale in sales_data 
            if (sale.get("tld") == tld and 
                sale.get("date", datetime.min) >= cutoff_date and
                sale.get("sold_price"))
        ]
        
        if len(recent_sales) < 10:
            return {"trend": "insufficient_data", "confidence": 0.0}
        
        # Sort by date and calculate trend
        recent_sales.sort(key=lambda x: x["date"])
        
        # Calculate monthly medians
        monthly_medians = defaultdict(list)
        for sale in recent_sales:
            month_key = sale["date"].strftime("%Y-%m")
            monthly_medians[month_key].append(float(sale["sold_price"]))
        
        # Convert to time series
        time_series = []
        for month_key in sorted(monthly_medians.keys()):
            time_series.append(median(monthly_medians[month_key]))
        
        if len(time_series) < 3:
            return {"trend": "insufficient_data", "confidence": 0.0}
        
        # Calculate trend using linear regression
        x = list(range(len(time_series)))
        y = time_series
        
        n = len(x)
        sum_x = sum(x)
        sum_y = sum(y)
        sum_xy = sum(x[i] * y[i] for i in range(n))
        sum_x2 = sum(x[i] * x[i] for i in range(n))
        
        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
        
        # Classify trend
        avg_price = mean(y)
        relative_slope = abs(slope) / avg_price if avg_price > 0 else 0
        
        if relative_slope < 0.05:
            trend = "stable"
        elif slope > 0:
            trend = "increasing" if relative_slope > 0.1 else "slightly_increasing"
        else:
            trend = "decreasing" if relative_slope > 0.1 else "slightly_decreasing"
        
        # Calculate confidence based on data consistency
        if len(y) > 1:
            r_squared = self._calculate_r_squared(x, y, slope)
            confidence = min(r_squared, 0.95)
        else:
            confidence = 0.5
        
        return {
            "trend": trend,
            "slope": slope,
            "confidence": confidence,
            "data_points": len(recent_sales),
            "time_series": time_series,
            "avg_price": avg_price
        }
    
    def _calculate_r_squared(self, x: List[float], y: List[float], slope: float) -> float:
        """Calculate R-squared for trend line."""
        if not x or not y or len(x) != len(y):
            return 0.0
            
        y_mean = mean(y)
        intercept = y_mean - slope * mean(x)
        
        ss_tot = sum((yi - y_mean) ** 2 for yi in y)
        ss_res = sum((yi - (slope * xi + intercept)) ** 2 for xi, yi in zip(x, y))
        
        if ss_tot == 0:
            return 0.0
            
        return max(0.0, 1 - (ss_res / ss_tot))


class MLValuationModel:
    """Machine learning-based domain valuation model."""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_importance = {}
        self.is_trained = False
    
    def prepare_features(self, domain_data: Dict[str, Any]) -> np.ndarray:
        """Extract and prepare features for ML model."""
        domain = domain_data.get("domain", "")
        
        # Basic domain features
        domain_parts = domain.split(".")
        domain_name = domain_parts[0] if domain_parts else ""
        tld = domain_parts[-1] if len(domain_parts) > 1 else ""
        
        features = [
            len(domain_name),  # Domain length
            domain_name.count("-"),  # Number of hyphens
            len([c for c in domain_name if c.isdigit()]),  # Number of digits
            len([c for c in domain_name if c.isalpha()]),  # Number of letters
            1 if tld in ["com", "io", "ai", "co"] else 0,  # Premium TLD
            float(domain_data.get("dr", 0)),  # Domain Rating
            float(domain_data.get("da", 0)),  # Domain Authority
            float(domain_data.get("ref_domains", 0)),  # Referring domains
            float(domain_data.get("backlinks", 0)),  # Total backlinks
            float(domain_data.get("organic_traffic", 0)),  # Organic traffic
            float(domain_data.get("spam_pct", 0)),  # Spam percentage
            1 if domain_data.get("expired", False) else 0,  # Is expired
            self._get_keyword_score(domain_name),  # Keyword quality score
            self._get_brandability_score(domain_name),  # Brandability score
        ]
        
        return np.array(features).reshape(1, -1)
    
    def _get_keyword_score(self, domain_name: str) -> float:
        """Calculate keyword quality score based on common valuable keywords."""
        valuable_keywords = [
            "app", "api", "cloud", "ai", "shop", "store", "deal", "best", 
            "top", "pro", "expert", "consulting", "service", "solution"
        ]
        
        score = 0
        domain_lower = domain_name.lower()
        for keyword in valuable_keywords:
            if keyword in domain_lower:
                score += len(keyword) / len(domain_name)
        
        return min(score, 1.0)
    
    def _get_brandability_score(self, domain_name: str) -> float:
        """Calculate brandability score based on domain characteristics."""
        if len(domain_name) == 0:
            return 0.0
            
        # Factors that improve brandability
        score = 0.5  # Base score
        
        # Length optimization (6-12 characters ideal)
        if 6 <= len(domain_name) <= 12:
            score += 0.2
        elif len(domain_name) < 6:
            score += 0.1
        
        # No numbers or hyphens
        if domain_name.isalpha():
            score += 0.2
        
        # Pronounceable (vowel distribution)
        vowels = len([c for c in domain_name.lower() if c in "aeiou"])
        consonants = len(domain_name) - vowels
        if vowels > 0 and consonants > 0:
            vowel_ratio = vowels / len(domain_name)
            if 0.2 <= vowel_ratio <= 0.6:
                score += 0.1
        
        return min(score, 1.0)
    
    def train(self, training_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Train the ML valuation model."""
        if len(training_data) < 50:
            return {"error": "Insufficient training data (minimum 50 samples required)"}
        
        # Prepare features and targets
        X = []
        y = []
        
        for item in training_data:
            if item.get("sold_price") and item.get("domain"):
                features = self.prepare_features(item).flatten()
                X.append(features)
                y.append(float(item["sold_price"]))
        
        if len(X) < 50:
            return {"error": "Insufficient valid training samples"}
        
        X = np.array(X)
        y = np.array(y)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42
        )
        
        # Train ensemble model
        self.model = GradientBoostingRegressor(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=6,
            random_state=42
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test)
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        # Store feature importance
        feature_names = [
            "domain_length", "hyphens", "digits", "letters", "premium_tld",
            "dr", "da", "ref_domains", "backlinks", "organic_traffic", 
            "spam_pct", "expired", "keyword_score", "brandability_score"
        ]
        
        self.feature_importance = dict(zip(
            feature_names, 
            self.model.feature_importances_
        ))
        
        self.is_trained = True
        
        return {
            "mae": mae,
            "r2_score": r2,
            "training_samples": len(X_train),
            "test_samples": len(X_test),
            "feature_importance": self.feature_importance
        }
    
    def predict(self, domain_data: Dict[str, Any]) -> Dict[str, Any]:
        """Predict domain value using trained ML model."""
        if not self.is_trained:
            return {"error": "Model not trained yet"}
        
        features = self.prepare_features(domain_data)
        features_scaled = self.scaler.transform(features)
        
        prediction = self.model.predict(features_scaled)[0]
        
        # Get prediction interval (rough approximation)
        # In a production system, you'd use proper uncertainty quantification
        confidence_factor = 0.2  # ±20% confidence interval
        lower_bound = prediction * (1 - confidence_factor)
        upper_bound = prediction * (1 + confidence_factor)
        
        return {
            "predicted_value": round(prediction, 2),
            "confidence_interval": {
                "lower": round(lower_bound, 2),
                "upper": round(upper_bound, 2)
            },
            "model_confidence": min(0.9, max(0.5, self.feature_importance.get("dr", 0.5)))
        }


class RiskAssessment:
    """Assess investment risks for domain acquisitions."""
    
    def assess_domain_risk(self, domain_data: Dict[str, Any], 
                          market_data: Dict[str, Any]) -> Dict[str, Any]:
        """Comprehensive risk assessment for a domain investment."""
        
        risk_factors = {}
        overall_risk = 0.0
        
        # Market risk
        market_trend = market_data.get("trend", "stable")
        if market_trend in ["decreasing", "slightly_decreasing"]:
            risk_factors["market_trend"] = {"score": 0.7, "description": "Declining market trend"}
            overall_risk += 0.7 * 0.3
        elif market_trend in ["stable", "slightly_increasing"]:
            risk_factors["market_trend"] = {"score": 0.3, "description": "Stable market conditions"}
            overall_risk += 0.3 * 0.3
        else:
            risk_factors["market_trend"] = {"score": 0.1, "description": "Growing market trend"}
            overall_risk += 0.1 * 0.3
        
        # Liquidity risk (based on TLD popularity)
        tld = domain_data.get("domain", "").split(".")[-1]
        tld_liquidity = {"com": 0.1, "io": 0.3, "ai": 0.4, "co": 0.5, "net": 0.6}.get(tld, 0.8)
        risk_factors["liquidity"] = {
            "score": tld_liquidity,
            "description": f"TLD .{tld} liquidity risk"
        }
        overall_risk += tld_liquidity * 0.2
        
        # Quality risk
        spam_pct = float(domain_data.get("spam_pct", 0))
        if spam_pct > 20:
            quality_risk = 0.8
            description = "High spam percentage detected"
        elif spam_pct > 10:
            quality_risk = 0.5
            description = "Moderate spam concerns"
        else:
            quality_risk = 0.2
            description = "Clean domain profile"
        
        risk_factors["quality"] = {"score": quality_risk, "description": description}
        overall_risk += quality_risk * 0.2
        
        # Competition risk
        dr = float(domain_data.get("dr", 0))
        if dr < 10:
            comp_risk = 0.6
            comp_desc = "Low authority may face strong competition"
        elif dr < 30:
            comp_risk = 0.3
            comp_desc = "Moderate competitive position"
        else:
            comp_risk = 0.1
            comp_desc = "Strong competitive advantage"
        
        risk_factors["competition"] = {"score": comp_risk, "description": comp_desc}
        overall_risk += comp_risk * 0.15
        
        # Valuation risk
        predicted_value = domain_data.get("predicted_value", 0)
        asking_price = domain_data.get("asking_price", predicted_value)
        
        if asking_price > predicted_value * 1.5:
            val_risk = 0.9
            val_desc = "Significantly overpriced"
        elif asking_price > predicted_value * 1.2:
            val_risk = 0.6
            val_desc = "Moderately overpriced"
        elif asking_price < predicted_value * 0.8:
            val_risk = 0.2
            val_desc = "Good value opportunity"
        else:
            val_risk = 0.3
            val_desc = "Fair market pricing"
        
        risk_factors["valuation"] = {"score": val_risk, "description": val_desc}
        overall_risk += val_risk * 0.15
        
        # Normalize overall risk (0-1 scale)
        overall_risk = min(1.0, max(0.0, overall_risk))
        
        # Risk classification
        if overall_risk < 0.3:
            risk_level = "LOW"
        elif overall_risk < 0.6:
            risk_level = "MEDIUM"
        else:
            risk_level = "HIGH"
        
        return {
            "overall_risk_score": round(overall_risk, 3),
            "risk_level": risk_level,
            "risk_factors": risk_factors,
            "recommendation": self._get_risk_recommendation(overall_risk, risk_factors)
        }
    
    def _get_risk_recommendation(self, overall_risk: float, 
                               risk_factors: Dict[str, Any]) -> str:
        """Generate risk-based investment recommendation."""
        if overall_risk < 0.3:
            return "LOW RISK: Good investment opportunity with favorable conditions"
        elif overall_risk < 0.5:
            return "MODERATE RISK: Acceptable investment with some caution points"
        elif overall_risk < 0.7:
            return "HIGH RISK: Proceed with caution, consider smaller position"
        else:
            return "VERY HIGH RISK: Not recommended unless exceptional circumstances"


def predict_time_to_sell(domain_data: Dict[str, Any], 
                        market_data: Dict[str, Any]) -> Dict[str, Any]:
    """Predict expected time to sell a domain."""
    
    # Base time factors
    base_months = 6.0  # Average baseline
    
    # Adjust for market conditions
    trend = market_data.get("trend", "stable")
    if trend == "increasing":
        market_factor = 0.7
    elif trend == "stable":
        market_factor = 1.0
    elif trend == "decreasing":
        market_factor = 1.5
    else:
        market_factor = 1.0
    
    # Adjust for domain quality
    dr = float(domain_data.get("dr", 0))
    da = float(domain_data.get("da", 0))
    
    authority_score = (dr + da) / 200.0  # Normalize to 0-1
    quality_factor = 1.0 - (authority_score * 0.4)  # Higher authority = faster sale
    
    # Adjust for TLD
    tld = domain_data.get("domain", "").split(".")[-1]
    tld_factors = {"com": 0.8, "io": 1.0, "ai": 1.1, "co": 1.2, "net": 1.3}
    tld_factor = tld_factors.get(tld, 1.5)
    
    # Calculate expected time
    expected_months = base_months * market_factor * quality_factor * tld_factor
    
    # Add confidence interval
    std_dev = expected_months * 0.3  # 30% standard deviation
    
    return {
        "expected_months": round(expected_months, 1),
        "confidence_interval": {
            "optimistic": round(max(1.0, expected_months - std_dev), 1),
            "pessimistic": round(expected_months + std_dev, 1)
        },
        "factors_considered": {
            "market_trend": trend,
            "authority_score": round(authority_score, 2),
            "tld_factor": tld_factor
        }
    }