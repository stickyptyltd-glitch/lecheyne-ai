# app/core/analytics.py
"""
Advanced analytics and reporting system for domain portfolio management.
Provides comprehensive insights, ROI tracking, and performance metrics.
"""

from __future__ import annotations
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import json
import logging
from collections import defaultdict
import statistics

@dataclass
class PortfolioMetrics:
    """Portfolio-level performance metrics."""
    total_domains: int
    total_investment: float
    total_revenue: float
    total_profit: float
    roi_percentage: float
    avg_holding_period: float
    success_rate: float
    active_domains: int
    sold_domains: int
    
@dataclass
class DomainPerformance:
    """Individual domain performance tracking."""
    domain: str
    purchase_price: float
    current_value: float
    revenue_generated: float
    holding_period_days: int
    roi_percentage: float
    status: str  # active, sold, listed
    risk_score: float
    performance_grade: str

@dataclass
class MarketTrend:
    """Market trend analysis data."""
    niche: str
    trend_direction: str  # up, down, stable
    trend_strength: float  # 0.0 to 1.0
    avg_sale_price: float
    avg_time_to_sell: int
    success_rate: float
    competition_level: float

class AdvancedAnalytics:
    """Advanced analytics engine for domain portfolio management."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = self._setup_logging()
        
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for analytics."""
        logger = logging.getLogger('analytics')
        logger.setLevel(logging.INFO)
        return logger
    
    def analyze_portfolio_performance(self, domains_data: List[Dict[str, Any]]) -> PortfolioMetrics:
        """Analyze overall portfolio performance."""
        if not domains_data:
            return PortfolioMetrics(0, 0, 0, 0, 0, 0, 0, 0, 0)
        
        total_investment = sum(d.get('purchase_price', 0) for d in domains_data)
        total_revenue = sum(d.get('revenue_generated', 0) for d in domains_data)
        total_profit = total_revenue - total_investment
        
        roi_percentage = (total_profit / total_investment * 100) if total_investment > 0 else 0
        
        # Calculate holding periods
        holding_periods = []
        for domain in domains_data:
            if domain.get('purchase_date'):
                purchase_date = datetime.fromisoformat(domain['purchase_date'])
                end_date = datetime.fromisoformat(domain.get('sale_date', datetime.now().isoformat()))
                holding_periods.append((end_date - purchase_date).days)
        
        avg_holding_period = statistics.mean(holding_periods) if holding_periods else 0
        
        # Calculate success rate (domains with positive ROI)
        profitable_domains = sum(1 for d in domains_data if d.get('revenue_generated', 0) > d.get('purchase_price', 0))
        success_rate = (profitable_domains / len(domains_data) * 100) if domains_data else 0
        
        active_domains = sum(1 for d in domains_data if d.get('status') == 'active')
        sold_domains = sum(1 for d in domains_data if d.get('status') == 'sold')
        
        return PortfolioMetrics(
            total_domains=len(domains_data),
            total_investment=total_investment,
            total_revenue=total_revenue,
            total_profit=total_profit,
            roi_percentage=roi_percentage,
            avg_holding_period=avg_holding_period,
            success_rate=success_rate,
            active_domains=active_domains,
            sold_domains=sold_domains
        )
    
    def analyze_domain_performance(self, domain_data: Dict[str, Any]) -> DomainPerformance:
        """Analyze individual domain performance."""
        purchase_price = domain_data.get('purchase_price', 0)
        current_value = domain_data.get('current_value', purchase_price)
        revenue_generated = domain_data.get('revenue_generated', 0)
        
        # Calculate holding period
        if domain_data.get('purchase_date'):
            purchase_date = datetime.fromisoformat(domain_data['purchase_date'])
            end_date = datetime.fromisoformat(domain_data.get('sale_date', datetime.now().isoformat()))
            holding_period_days = (end_date - purchase_date).days
        else:
            holding_period_days = 0
        
        # Calculate ROI
        roi_percentage = ((revenue_generated - purchase_price) / purchase_price * 100) if purchase_price > 0 else 0
        
        # Determine performance grade
        performance_grade = self._calculate_performance_grade(roi_percentage, holding_period_days)
        
        return DomainPerformance(
            domain=domain_data.get('domain', ''),
            purchase_price=purchase_price,
            current_value=current_value,
            revenue_generated=revenue_generated,
            holding_period_days=holding_period_days,
            roi_percentage=roi_percentage,
            status=domain_data.get('status', 'active'),
            risk_score=domain_data.get('risk_score', 0.5),
            performance_grade=performance_grade
        )
    
    def _calculate_performance_grade(self, roi_percentage: float, holding_period_days: int) -> str:
        """Calculate performance grade based on ROI and holding period."""
        # Annualized ROI for fair comparison
        if holding_period_days > 0:
            annualized_roi = roi_percentage * (365 / holding_period_days)
        else:
            annualized_roi = roi_percentage
        
        if annualized_roi >= 100:
            return "A+"
        elif annualized_roi >= 50:
            return "A"
        elif annualized_roi >= 25:
            return "B+"
        elif annualized_roi >= 10:
            return "B"
        elif annualized_roi >= 0:
            return "C"
        else:
            return "D"
    
    def analyze_market_trends(self, domains_data: List[Dict[str, Any]]) -> List[MarketTrend]:
        """Analyze market trends by niche."""
        niche_data = defaultdict(list)
        
        # Group domains by niche
        for domain in domains_data:
            niche = domain.get('niche', 'general')
            niche_data[niche].append(domain)
        
        trends = []
        for niche, domains in niche_data.items():
            trend = self._analyze_niche_trend(niche, domains)
            trends.append(trend)
        
        return sorted(trends, key=lambda x: x.trend_strength, reverse=True)
    
    def _analyze_niche_trend(self, niche: str, domains: List[Dict[str, Any]]) -> MarketTrend:
        """Analyze trend for a specific niche."""
        if not domains:
            return MarketTrend(niche, "stable", 0.0, 0.0, 0, 0.0, 0.5)
        
        # Calculate average metrics
        sale_prices = [d.get('sale_price', d.get('current_value', 0)) for d in domains if d.get('status') == 'sold']
        avg_sale_price = statistics.mean(sale_prices) if sale_prices else 0
        
        # Calculate time to sell
        times_to_sell = []
        for domain in domains:
            if domain.get('status') == 'sold' and domain.get('purchase_date') and domain.get('sale_date'):
                purchase_date = datetime.fromisoformat(domain['purchase_date'])
                sale_date = datetime.fromisoformat(domain['sale_date'])
                times_to_sell.append((sale_date - purchase_date).days)
        
        avg_time_to_sell = int(statistics.mean(times_to_sell)) if times_to_sell else 0
        
        # Calculate success rate
        profitable_domains = sum(1 for d in domains if d.get('revenue_generated', 0) > d.get('purchase_price', 0))
        success_rate = (profitable_domains / len(domains)) if domains else 0
        
        # Determine trend direction and strength
        trend_direction, trend_strength = self._calculate_trend_metrics(domains)
        
        # Estimate competition level
        competition_level = self._estimate_competition_level(niche, len(domains))
        
        return MarketTrend(
            niche=niche,
            trend_direction=trend_direction,
            trend_strength=trend_strength,
            avg_sale_price=avg_sale_price,
            avg_time_to_sell=avg_time_to_sell,
            success_rate=success_rate,
            competition_level=competition_level
        )
    
    def _calculate_trend_metrics(self, domains: List[Dict[str, Any]]) -> Tuple[str, float]:
        """Calculate trend direction and strength."""
        # Simple trend analysis based on recent performance
        recent_domains = [d for d in domains if self._is_recent_domain(d)]
        older_domains = [d for d in domains if not self._is_recent_domain(d)]
        
        if not recent_domains or not older_domains:
            return "stable", 0.3
        
        recent_avg_roi = statistics.mean([d.get('roi_percentage', 0) for d in recent_domains])
        older_avg_roi = statistics.mean([d.get('roi_percentage', 0) for d in older_domains])
        
        roi_change = recent_avg_roi - older_avg_roi
        
        if roi_change > 10:
            return "up", min(1.0, abs(roi_change) / 50)
        elif roi_change < -10:
            return "down", min(1.0, abs(roi_change) / 50)
        else:
            return "stable", 0.3
    
    def _is_recent_domain(self, domain: Dict[str, Any]) -> bool:
        """Check if domain activity is recent (last 6 months)."""
        if not domain.get('purchase_date'):
            return False
        
        purchase_date = datetime.fromisoformat(domain['purchase_date'])
        return (datetime.now() - purchase_date).days <= 180
    
    def _estimate_competition_level(self, niche: str, domain_count: int) -> float:
        """Estimate competition level for a niche."""
        # High competition niches
        high_competition = ['finance', 'insurance', 'legal', 'medical', 'casino']
        medium_competition = ['business', 'technology', 'health', 'education']
        
        base_competition = 0.5
        
        if any(comp in niche.lower() for comp in high_competition):
            base_competition = 0.8
        elif any(comp in niche.lower() for comp in medium_competition):
            base_competition = 0.6
        
        # Adjust based on domain count (more domains = more competition)
        if domain_count > 20:
            base_competition += 0.1
        elif domain_count < 5:
            base_competition -= 0.1
        
        return max(0.0, min(1.0, base_competition))

    def generate_roi_projections(self, domain_data: Dict[str, Any], projection_months: int = 12) -> Dict[str, Any]:
        """Generate ROI projections for a domain."""
        current_value = domain_data.get('current_value', domain_data.get('purchase_price', 0))
        monthly_revenue = domain_data.get('monthly_revenue', 0)
        growth_rate = domain_data.get('growth_rate', 0.05)  # 5% monthly growth default

        projections = {}
        cumulative_revenue = 0

        for month in range(1, projection_months + 1):
            # Apply growth rate
            projected_monthly = monthly_revenue * ((1 + growth_rate) ** month)
            cumulative_revenue += projected_monthly

            roi = ((cumulative_revenue - current_value) / current_value * 100) if current_value > 0 else 0

            projections[f"month_{month}"] = {
                "monthly_revenue": round(projected_monthly, 2),
                "cumulative_revenue": round(cumulative_revenue, 2),
                "roi_percentage": round(roi, 2),
                "break_even": cumulative_revenue >= current_value
            }

        return {
            "projections": projections,
            "break_even_month": self._calculate_break_even_month(current_value, monthly_revenue, growth_rate),
            "year_end_roi": projections.get(f"month_{min(12, projection_months)}", {}).get("roi_percentage", 0),
            "confidence_level": self._calculate_projection_confidence(domain_data)
        }

    def _calculate_break_even_month(self, investment: float, monthly_revenue: float, growth_rate: float) -> int:
        """Calculate break-even month."""
        if monthly_revenue <= 0:
            return -1  # Never breaks even

        cumulative = 0
        for month in range(1, 61):  # Max 5 years
            cumulative += monthly_revenue * ((1 + growth_rate) ** month)
            if cumulative >= investment:
                return month

        return -1  # Doesn't break even in 5 years

    def _calculate_projection_confidence(self, domain_data: Dict[str, Any]) -> str:
        """Calculate confidence level for projections."""
        confidence_score = 0.5  # Base confidence

        # Domain authority factor
        dr = domain_data.get('dr', 0)
        if dr >= 30:
            confidence_score += 0.2
        elif dr >= 20:
            confidence_score += 0.1

        # Historical performance factor
        if domain_data.get('revenue_generated', 0) > 0:
            confidence_score += 0.2

        # Risk score factor
        risk_score = domain_data.get('risk_score', 0.5)
        confidence_score += (1 - risk_score) * 0.1

        if confidence_score >= 0.8:
            return "HIGH"
        elif confidence_score >= 0.6:
            return "MEDIUM"
        else:
            return "LOW"

    def analyze_risk_distribution(self, domains_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze risk distribution across portfolio."""
        if not domains_data:
            return {"error": "No domain data provided"}

        risk_scores = [d.get('risk_score', 0.5) for d in domains_data]

        risk_categories = {
            "low_risk": sum(1 for r in risk_scores if r <= 0.3),
            "medium_risk": sum(1 for r in risk_scores if 0.3 < r <= 0.6),
            "high_risk": sum(1 for r in risk_scores if r > 0.6)
        }

        total_domains = len(domains_data)
        risk_percentages = {
            category: (count / total_domains * 100) if total_domains > 0 else 0
            for category, count in risk_categories.items()
        }

        # Calculate risk-adjusted returns
        risk_adjusted_returns = []
        for domain in domains_data:
            roi = domain.get('roi_percentage', 0)
            risk = domain.get('risk_score', 0.5)
            risk_adjusted_roi = roi / (1 + risk) if risk < 1 else roi / 2
            risk_adjusted_returns.append(risk_adjusted_roi)

        avg_risk_adjusted_return = statistics.mean(risk_adjusted_returns) if risk_adjusted_returns else 0

        return {
            "risk_distribution": risk_categories,
            "risk_percentages": risk_percentages,
            "average_risk_score": statistics.mean(risk_scores),
            "risk_adjusted_return": avg_risk_adjusted_return,
            "portfolio_risk_grade": self._calculate_portfolio_risk_grade(statistics.mean(risk_scores)),
            "diversification_score": self._calculate_diversification_score(domains_data)
        }

    def _calculate_portfolio_risk_grade(self, avg_risk: float) -> str:
        """Calculate portfolio risk grade."""
        if avg_risk <= 0.2:
            return "CONSERVATIVE"
        elif avg_risk <= 0.4:
            return "MODERATE"
        elif avg_risk <= 0.6:
            return "AGGRESSIVE"
        else:
            return "SPECULATIVE"

    def _calculate_diversification_score(self, domains_data: List[Dict[str, Any]]) -> float:
        """Calculate portfolio diversification score."""
        if not domains_data:
            return 0.0

        # Count unique niches
        niches = set(d.get('niche', 'general') for d in domains_data)
        niche_diversity = len(niches) / len(domains_data)

        # Count price ranges
        price_ranges = defaultdict(int)
        for domain in domains_data:
            price = domain.get('purchase_price', 0)
            if price < 100:
                price_ranges['low'] += 1
            elif price < 500:
                price_ranges['medium'] += 1
            else:
                price_ranges['high'] += 1

        price_diversity = len([r for r in price_ranges.values() if r > 0]) / 3

        # Combine diversification factors
        diversification_score = (niche_diversity + price_diversity) / 2
        return min(1.0, diversification_score)

    def generate_performance_report(self, domains_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive performance report."""
        portfolio_metrics = self.analyze_portfolio_performance(domains_data)
        market_trends = self.analyze_market_trends(domains_data)
        risk_analysis = self.analyze_risk_distribution(domains_data)

        # Top performers
        domain_performances = [self.analyze_domain_performance(d) for d in domains_data]
        top_performers = sorted(domain_performances, key=lambda x: x.roi_percentage, reverse=True)[:5]
        worst_performers = sorted(domain_performances, key=lambda x: x.roi_percentage)[:5]

        # Performance insights
        insights = self._generate_performance_insights(portfolio_metrics, market_trends, risk_analysis)

        # Recommendations
        recommendations = self._generate_portfolio_recommendations(portfolio_metrics, risk_analysis, market_trends)

        return {
            "report_generated": datetime.now().isoformat(),
            "portfolio_overview": asdict(portfolio_metrics),
            "risk_analysis": risk_analysis,
            "market_trends": [asdict(trend) for trend in market_trends],
            "top_performers": [asdict(p) for p in top_performers],
            "worst_performers": [asdict(p) for p in worst_performers],
            "performance_insights": insights,
            "recommendations": recommendations,
            "next_review_date": (datetime.now() + timedelta(days=30)).isoformat()
        }

    def _generate_performance_insights(self, portfolio: PortfolioMetrics, trends: List[MarketTrend], risk: Dict[str, Any]) -> List[str]:
        """Generate actionable performance insights."""
        insights = []

        # ROI insights
        if portfolio.roi_percentage > 50:
            insights.append(f"🎉 Excellent portfolio performance with {portfolio.roi_percentage:.1f}% ROI")
        elif portfolio.roi_percentage > 20:
            insights.append(f"✅ Strong portfolio performance with {portfolio.roi_percentage:.1f}% ROI")
        elif portfolio.roi_percentage > 0:
            insights.append(f"📈 Positive portfolio performance with {portfolio.roi_percentage:.1f}% ROI")
        else:
            insights.append(f"⚠️ Portfolio showing negative returns ({portfolio.roi_percentage:.1f}% ROI)")

        # Success rate insights
        if portfolio.success_rate > 70:
            insights.append(f"🎯 High success rate of {portfolio.success_rate:.1f}% indicates strong domain selection")
        elif portfolio.success_rate < 40:
            insights.append(f"🔍 Low success rate of {portfolio.success_rate:.1f}% suggests need for better screening")

        # Market trend insights
        growing_niches = [t.niche for t in trends if t.trend_direction == "up"]
        if growing_niches:
            insights.append(f"📊 Growing niches: {', '.join(growing_niches[:3])}")

        declining_niches = [t.niche for t in trends if t.trend_direction == "down"]
        if declining_niches:
            insights.append(f"📉 Declining niches to watch: {', '.join(declining_niches[:3])}")

        # Risk insights
        risk_grade = risk.get('portfolio_risk_grade', 'MODERATE')
        diversification = risk.get('diversification_score', 0.5)

        if diversification < 0.3:
            insights.append("🎲 Portfolio lacks diversification - consider expanding into new niches")
        elif diversification > 0.7:
            insights.append("🌟 Well-diversified portfolio across niches and price ranges")

        if risk_grade == "SPECULATIVE":
            insights.append("⚠️ High-risk portfolio - consider balancing with safer investments")
        elif risk_grade == "CONSERVATIVE":
            insights.append("🛡️ Conservative portfolio - consider some higher-risk, higher-reward opportunities")

        return insights

    def _generate_portfolio_recommendations(self, portfolio: PortfolioMetrics, risk: Dict[str, Any], trends: List[MarketTrend]) -> List[Dict[str, str]]:
        """Generate actionable portfolio recommendations."""
        recommendations = []

        # ROI-based recommendations
        if portfolio.roi_percentage < 10:
            recommendations.append({
                "category": "Performance",
                "priority": "HIGH",
                "action": "Review underperforming domains for optimization or sale",
                "impact": "Improve overall portfolio ROI"
            })

        # Diversification recommendations
        diversification = risk.get('diversification_score', 0.5)
        if diversification < 0.4:
            recommendations.append({
                "category": "Risk Management",
                "priority": "MEDIUM",
                "action": "Diversify into additional niches and price ranges",
                "impact": "Reduce portfolio risk and improve stability"
            })

        # Market trend recommendations
        growing_trends = [t for t in trends if t.trend_direction == "up" and t.trend_strength > 0.6]
        if growing_trends:
            top_trend = growing_trends[0]
            recommendations.append({
                "category": "Growth Opportunity",
                "priority": "MEDIUM",
                "action": f"Consider increasing investment in {top_trend.niche} niche",
                "impact": f"Capitalize on {top_trend.trend_strength:.0%} growth trend"
            })

        # Risk-based recommendations
        avg_risk = risk.get('average_risk_score', 0.5)
        if avg_risk > 0.7:
            recommendations.append({
                "category": "Risk Management",
                "priority": "HIGH",
                "action": "Reduce portfolio risk by selling high-risk domains or adding safer investments",
                "impact": "Improve risk-adjusted returns"
            })

        # Holding period recommendations
        if portfolio.avg_holding_period > 365:
            recommendations.append({
                "category": "Liquidity",
                "priority": "MEDIUM",
                "action": "Consider selling long-held domains to improve capital turnover",
                "impact": "Increase portfolio liquidity and reinvestment opportunities"
            })

        return recommendations

    def analyze_portfolio_optimization(self, portfolio_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Advanced portfolio optimization analysis with recommendations."""
        if not portfolio_data:
            return {'error': 'No portfolio data provided'}

        # Current portfolio analysis
        current_metrics = self.analyze_portfolio_performance(portfolio_data)

        # Niche diversification analysis
        niche_analysis = self._analyze_niche_diversification(portfolio_data)

        # Risk-return optimization
        risk_return_analysis = self._analyze_risk_return_optimization(portfolio_data)

        # Liquidity analysis
        liquidity_analysis = self._analyze_portfolio_liquidity(portfolio_data)

        # Performance attribution
        performance_attribution = self._analyze_performance_attribution(portfolio_data)

        # Generate optimization recommendations
        optimization_recommendations = self._generate_optimization_recommendations(
            current_metrics, niche_analysis, risk_return_analysis, liquidity_analysis
        )

        return {
            'current_portfolio': asdict(current_metrics),
            'niche_diversification': niche_analysis,
            'risk_return_profile': risk_return_analysis,
            'liquidity_profile': liquidity_analysis,
            'performance_attribution': performance_attribution,
            'optimization_recommendations': optimization_recommendations,
            'portfolio_score': self._calculate_portfolio_score(current_metrics, niche_analysis, risk_return_analysis),
            'analysis_timestamp': datetime.utcnow().isoformat()
        }

    def _analyze_niche_diversification(self, portfolio_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze portfolio diversification across niches."""
        niche_counts = defaultdict(int)
        niche_values = defaultdict(float)

        total_value = 0
        for domain in portfolio_data:
            niche = domain.get('niche', 'Unknown')
            value = domain.get('current_value', domain.get('purchase_price', 0))

            niche_counts[niche] += 1
            niche_values[niche] += value
            total_value += value

        # Calculate concentration metrics
        niche_percentages = {niche: (value / total_value * 100) if total_value > 0 else 0
                           for niche, value in niche_values.items()}

        # Calculate Herfindahl-Hirschman Index for concentration
        hhi = sum((percentage / 100) ** 2 for percentage in niche_percentages.values())

        # Diversification score (inverse of concentration)
        diversification_score = 1 - hhi

        return {
            'niche_distribution': dict(niche_percentages),
            'niche_count': len(niche_counts),
            'concentration_index': hhi,
            'diversification_score': diversification_score,
            'largest_niche_percentage': max(niche_percentages.values()) if niche_percentages else 0,
            'diversification_grade': self._grade_diversification(diversification_score)
        }

    def _analyze_risk_return_optimization(self, portfolio_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze risk-return profile and optimization opportunities."""
        domain_metrics = []

        for domain in portfolio_data:
            investment = domain.get('purchase_price', 0)
            revenue = domain.get('revenue_generated', 0)
            risk_score = domain.get('risk_score', 0.5)

            if investment > 0:
                roi = ((revenue - investment) / investment * 100)
                domain_metrics.append({
                    'domain': domain.get('domain', ''),
                    'roi': roi,
                    'risk_score': risk_score,
                    'investment': investment
                })

        if not domain_metrics:
            return {'error': 'No valid domain metrics found'}

        # Calculate portfolio-level metrics
        portfolio_roi = statistics.mean([d['roi'] for d in domain_metrics])
        portfolio_risk = statistics.mean([d['risk_score'] for d in domain_metrics])

        # Calculate Sharpe ratio (risk-adjusted return)
        roi_std = statistics.stdev([d['roi'] for d in domain_metrics]) if len(domain_metrics) > 1 else 0
        sharpe_ratio = (portfolio_roi / roi_std) if roi_std > 0 else 0

        # Identify efficient frontier opportunities
        efficient_domains = [d for d in domain_metrics if d['roi'] > portfolio_roi and d['risk_score'] < portfolio_risk]

        return {
            'portfolio_roi': portfolio_roi,
            'portfolio_risk': portfolio_risk,
            'sharpe_ratio': sharpe_ratio,
            'risk_return_grade': self._grade_risk_return(portfolio_roi, portfolio_risk),
            'efficient_domains': efficient_domains[:5],  # Top 5 efficient domains
            'optimization_potential': len(efficient_domains) / len(domain_metrics) if domain_metrics else 0
        }

    def analyze_niche_performance(self, portfolio_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze performance by niche/category."""
        niche_data = defaultdict(lambda: {
            'domains': [],
            'total_investment': 0,
            'total_revenue': 0,
            'domain_count': 0
        })

        # Group by niche
        for domain in portfolio_data:
            niche = domain.get('niche', 'Unknown')
            niche_data[niche]['domains'].append(domain)
            niche_data[niche]['total_investment'] += domain.get('purchase_price', 0)
            niche_data[niche]['total_revenue'] += domain.get('revenue_generated', 0)
            niche_data[niche]['domain_count'] += 1

        # Calculate niche metrics
        niche_breakdown = {}
        for niche, data in niche_data.items():
            investment = data['total_investment']
            revenue = data['total_revenue']

            # Calculate ROI
            roi = ((revenue - investment) / investment * 100) if investment > 0 else 0

            # Calculate success rate
            profitable = len([d for d in data['domains']
                            if d.get('revenue_generated', 0) > d.get('purchase_price', 0)])
            success_rate = (profitable / data['domain_count'] * 100) if data['domain_count'] > 0 else 0

            niche_breakdown[niche] = {
                'domain_count': data['domain_count'],
                'total_investment': investment,
                'total_revenue': revenue,
                'roi_percentage': roi,
                'success_rate': success_rate
            }

        # Rank niches by performance
        ranked_niches = sorted(niche_breakdown.items(),
                             key=lambda x: x[1]['roi_percentage'], reverse=True)

        return {
            'niche_breakdown': niche_breakdown,
            'top_performing_niches': ranked_niches[:5],
            'worst_performing_niches': ranked_niches[-3:],
            'niche_diversity_score': len(niche_breakdown)
        }

    def analyze_risk_distribution(self, portfolio_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze risk distribution across portfolio."""
        risk_levels = defaultdict(int)
        risk_scores = []

        for domain in portfolio_data:
            risk_score = domain.get('risk_score', 0.5)
            risk_scores.append(risk_score)

            # Categorize risk level
            if risk_score < 0.3:
                risk_level = 'LOW'
            elif risk_score < 0.6:
                risk_level = 'MEDIUM'
            else:
                risk_level = 'HIGH'

            risk_levels[risk_level] += 1

        total_domains = len(portfolio_data)

        # Calculate risk distribution percentages
        risk_distribution = {}
        for level, count in risk_levels.items():
            risk_distribution[level] = {
                'count': count,
                'percentage': (count / total_domains * 100) if total_domains > 0 else 0
            }

        # Calculate portfolio risk metrics
        avg_risk_score = statistics.mean(risk_scores) if risk_scores else 0.5

        # Determine portfolio risk grade
        if avg_risk_score < 0.3:
            portfolio_risk_grade = "LOW"
        elif avg_risk_score < 0.6:
            portfolio_risk_grade = "MEDIUM"
        else:
            portfolio_risk_grade = "HIGH"

        return {
            'risk_distribution': risk_distribution,
            'portfolio_risk_grade': portfolio_risk_grade,
            'avg_risk_score': avg_risk_score,
            'diversification_score': len(set(d.get('niche', 'Unknown') for d in portfolio_data)) / len(portfolio_data) if portfolio_data else 0
        }

    def _grade_diversification(self, diversification_score: float) -> str:
        """Grade portfolio diversification."""
        if diversification_score >= 0.8:
            return "EXCELLENT"
        elif diversification_score >= 0.6:
            return "GOOD"
        elif diversification_score >= 0.4:
            return "FAIR"
        else:
            return "POOR"

    def _grade_risk_return(self, roi: float, risk: float) -> str:
        """Grade risk-return profile."""
        if roi > 50 and risk < 0.3:
            return "EXCELLENT"
        elif roi > 30 and risk < 0.5:
            return "GOOD"
        elif roi > 10 and risk < 0.7:
            return "FAIR"
        else:
            return "POOR"

    def _calculate_portfolio_score(self, metrics: PortfolioMetrics,
                                 niche_analysis: Dict[str, Any],
                                 risk_return: Dict[str, Any]) -> float:
        """Calculate overall portfolio score."""
        # ROI component (40%)
        roi_score = min(metrics.roi_percentage / 100, 1.0) * 0.4

        # Diversification component (30%)
        div_score = niche_analysis.get('diversification_score', 0.5) * 0.3

        # Risk-return component (30%)
        sharpe_ratio = risk_return.get('sharpe_ratio', 0)
        risk_return_score = min(abs(sharpe_ratio) / 2, 1.0) * 0.3

        return roi_score + div_score + risk_return_score

    def _analyze_portfolio_liquidity(self, portfolio_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze portfolio liquidity."""
        total_value = sum(d.get('current_value', d.get('purchase_price', 0)) for d in portfolio_data)
        liquid_assets = sum(d.get('current_value', d.get('purchase_price', 0))
                          for d in portfolio_data if d.get('status') == 'listed')

        liquidity_ratio = (liquid_assets / total_value) if total_value > 0 else 0

        return {
            'liquidity_ratio': liquidity_ratio,
            'liquid_value': liquid_assets,
            'total_value': total_value,
            'liquidity_grade': 'HIGH' if liquidity_ratio > 0.3 else 'MEDIUM' if liquidity_ratio > 0.1 else 'LOW'
        }

    def _analyze_performance_attribution(self, portfolio_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze what factors contribute to portfolio performance."""
        niche_performance = {}

        for domain in portfolio_data:
            niche = domain.get('niche', 'Unknown')
            investment = domain.get('purchase_price', 0)
            revenue = domain.get('revenue_generated', 0)

            if niche not in niche_performance:
                niche_performance[niche] = {'investment': 0, 'revenue': 0, 'count': 0}

            niche_performance[niche]['investment'] += investment
            niche_performance[niche]['revenue'] += revenue
            niche_performance[niche]['count'] += 1

        # Calculate contribution to overall performance
        total_profit = sum(d['revenue'] - d['investment'] for d in niche_performance.values())

        attribution = {}
        for niche, data in niche_performance.items():
            profit = data['revenue'] - data['investment']
            contribution = (profit / total_profit * 100) if total_profit != 0 else 0

            attribution[niche] = {
                'profit_contribution': contribution,
                'domain_count': data['count'],
                'avg_roi': ((data['revenue'] - data['investment']) / data['investment'] * 100) if data['investment'] > 0 else 0
            }

        return attribution

    def _generate_optimization_recommendations(self, current_metrics: PortfolioMetrics,
                                             niche_analysis: Dict[str, Any],
                                             risk_return: Dict[str, Any],
                                             liquidity: Dict[str, Any]) -> List[str]:
        """Generate portfolio optimization recommendations."""
        recommendations = []

        # ROI-based recommendations
        if current_metrics.roi_percentage < 20:
            recommendations.append("Consider focusing on higher-ROI niches or improving domain selection criteria")

        # Diversification recommendations
        if niche_analysis.get('diversification_score', 0) < 0.5:
            recommendations.append("Increase portfolio diversification across different niches")

        # Risk-return recommendations
        if risk_return.get('sharpe_ratio', 0) < 1:
            recommendations.append("Optimize risk-adjusted returns by reducing high-risk, low-return investments")

        # Liquidity recommendations
        if liquidity.get('liquidity_ratio', 0) < 0.2:
            recommendations.append("Improve portfolio liquidity by listing more domains for sale")

        return recommendations

    def analyze_market_opportunities(self, portfolio_data: List[Dict[str, Any]],
                                   market_data: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Identify market opportunities based on portfolio and market analysis."""
        # Analyze current portfolio strengths and gaps
        portfolio_gaps = self._identify_portfolio_gaps(portfolio_data)

        # Market trend analysis
        market_trends = self._analyze_market_trends(portfolio_data)

        # Emerging niche identification
        emerging_niches = self._identify_emerging_niches(market_data or [])

        # Undervalued domain opportunities
        undervalued_opportunities = self._identify_undervalued_opportunities(portfolio_data)

        # Generate opportunity recommendations
        opportunities = self._generate_opportunity_recommendations(
            portfolio_gaps, market_trends, emerging_niches, undervalued_opportunities
        )

        return {
            'portfolio_gaps': portfolio_gaps,
            'market_trends': market_trends,
            'emerging_niches': emerging_niches,
            'undervalued_opportunities': undervalued_opportunities,
            'recommended_opportunities': opportunities,
            'opportunity_score': self._calculate_opportunity_score(opportunities),
            'analysis_date': datetime.utcnow().isoformat()
        }

    def _identify_portfolio_gaps(self, portfolio_data: List[Dict[str, Any]]) -> List[str]:
        """Identify gaps in portfolio diversification."""
        current_niches = set(d.get('niche', 'Unknown') for d in portfolio_data)
        all_niches = {'technology', 'business', 'health', 'finance', 'education', 'entertainment'}
        gaps = list(all_niches - current_niches)
        return gaps[:3]  # Top 3 gaps

    def _analyze_market_trends(self, portfolio_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze market trends for portfolio niches."""
        niche_trends = {}
        for domain in portfolio_data:
            niche = domain.get('niche', 'Unknown')
            if niche not in niche_trends:
                niche_trends[niche] = {
                    'trend_direction': 'stable',
                    'growth_rate': 0.05,  # 5% default growth
                    'market_size': 'medium'
                }
        return niche_trends

    def _identify_emerging_niches(self, market_data: List[Dict[str, Any]]) -> List[str]:
        """Identify emerging niches with growth potential."""
        # Mock emerging niches - in production this would use real market data
        emerging = ['ai', 'blockchain', 'sustainability', 'remote-work', 'fintech']
        return emerging[:3]

    def _identify_undervalued_opportunities(self, portfolio_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Identify undervalued domains in the portfolio."""
        undervalued = []
        for domain in portfolio_data:
            purchase_price = domain.get('purchase_price', 0)
            current_value = domain.get('current_value', purchase_price)
            if current_value > purchase_price * 1.5:  # 50% undervalued
                undervalued.append({
                    'domain': domain.get('domain'),
                    'potential_upside': ((current_value - purchase_price) / purchase_price * 100)
                })
        return undervalued

    def _generate_opportunity_recommendations(self, gaps: List[str], trends: Dict[str, Any],
                                            emerging: List[str], undervalued: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate opportunity recommendations."""
        recommendations = []

        # Gap-based recommendations
        for gap in gaps:
            recommendations.append({
                'type': 'diversification',
                'niche': gap,
                'reason': f'Portfolio lacks exposure to {gap} niche',
                'priority': 'medium'
            })

        # Emerging niche recommendations
        for niche in emerging:
            recommendations.append({
                'type': 'emerging_opportunity',
                'niche': niche,
                'reason': f'{niche} is an emerging high-growth niche',
                'priority': 'high'
            })

        return recommendations[:5]  # Top 5 recommendations

    def _calculate_opportunity_score(self, opportunities: List[Dict[str, Any]]) -> float:
        """Calculate overall opportunity score."""
        if not opportunities:
            return 0.5

        high_priority = len([o for o in opportunities if o.get('priority') == 'high'])
        total_opportunities = len(opportunities)

        return min((high_priority / total_opportunities + 0.3), 1.0)
