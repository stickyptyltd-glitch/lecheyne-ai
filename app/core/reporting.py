# app/core/reporting.py
"""
Advanced reporting system for domain portfolio management.
Generates detailed reports, charts, and export capabilities.
"""

from __future__ import annotations
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json
import io
import base64
from dataclasses import asdict

from .analytics import AdvancedAnalytics, PortfolioMetrics, DomainPerformance, MarketTrend

class ReportGenerator:
    """Advanced report generation with visualizations and exports."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.analytics = AdvancedAnalytics(config)
        
        # Set up plotting style
        plt.style.use('seaborn-v0_8' if 'seaborn-v0_8' in plt.style.available else 'default')
        sns.set_palette("husl")
    
    def generate_executive_summary(self, domains_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate executive summary report."""
        portfolio_metrics = self.analytics.analyze_portfolio_performance(domains_data)
        risk_analysis = self.analytics.analyze_risk_distribution(domains_data)
        market_trends = self.analytics.analyze_market_trends(domains_data)
        
        # Key performance indicators
        kpis = self._calculate_kpis(portfolio_metrics, risk_analysis)
        
        # Executive insights
        insights = self._generate_executive_insights(portfolio_metrics, market_trends, risk_analysis)
        
        # Strategic recommendations
        strategic_recommendations = self._generate_strategic_recommendations(portfolio_metrics, market_trends, risk_analysis)
        
        return {
            "report_type": "Executive Summary",
            "generated_at": datetime.now().isoformat(),
            "reporting_period": self._get_reporting_period(domains_data),
            "key_metrics": asdict(portfolio_metrics),
            "kpis": kpis,
            "executive_insights": insights,
            "strategic_recommendations": strategic_recommendations,
            "risk_summary": {
                "overall_risk_grade": risk_analysis.get('portfolio_risk_grade', 'MODERATE'),
                "diversification_score": risk_analysis.get('diversification_score', 0.5),
                "risk_adjusted_return": risk_analysis.get('risk_adjusted_return', 0)
            },
            "market_outlook": self._generate_market_outlook(market_trends)
        }
    
    def _calculate_kpis(self, portfolio: PortfolioMetrics, risk: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate key performance indicators."""
        return {
            "total_portfolio_value": portfolio.total_investment + portfolio.total_profit,
            "monthly_roi": portfolio.roi_percentage / 12 if portfolio.avg_holding_period > 30 else portfolio.roi_percentage,
            "risk_adjusted_roi": risk.get('risk_adjusted_return', 0),
            "portfolio_efficiency": portfolio.success_rate / 100 * (1 - risk.get('average_risk_score', 0.5)),
            "capital_turnover": 365 / portfolio.avg_holding_period if portfolio.avg_holding_period > 0 else 0,
            "profit_margin": (portfolio.total_profit / portfolio.total_revenue * 100) if portfolio.total_revenue > 0 else 0
        }
    
    def _generate_executive_insights(self, portfolio: PortfolioMetrics, trends: List[MarketTrend], risk: Dict[str, Any]) -> List[str]:
        """Generate high-level executive insights."""
        insights = []
        
        # Performance insight
        if portfolio.roi_percentage > 30:
            insights.append(f"Portfolio delivering exceptional returns at {portfolio.roi_percentage:.1f}% ROI, significantly outperforming market benchmarks.")
        elif portfolio.roi_percentage > 15:
            insights.append(f"Strong portfolio performance with {portfolio.roi_percentage:.1f}% ROI, indicating effective domain selection and management.")
        else:
            insights.append(f"Portfolio performance at {portfolio.roi_percentage:.1f}% ROI requires strategic review and optimization.")
        
        # Market opportunity insight
        growing_niches = [t.niche for t in trends if t.trend_direction == "up" and t.trend_strength > 0.5]
        if growing_niches:
            insights.append(f"Significant growth opportunities identified in {', '.join(growing_niches[:2])} sectors with strong upward trends.")
        
        # Risk management insight
        risk_grade = risk.get('portfolio_risk_grade', 'MODERATE')
        diversification = risk.get('diversification_score', 0.5)
        
        if risk_grade == "SPECULATIVE" and diversification < 0.4:
            insights.append("Portfolio exhibits high concentration risk - immediate diversification recommended to protect capital.")
        elif diversification > 0.7 and risk_grade in ["CONSERVATIVE", "MODERATE"]:
            insights.append("Well-balanced portfolio with strong risk management and diversification across multiple sectors.")
        
        # Operational efficiency insight
        if portfolio.avg_holding_period < 180:
            insights.append("Efficient capital deployment with quick domain turnover, maximizing reinvestment opportunities.")
        elif portfolio.avg_holding_period > 365:
            insights.append("Extended holding periods may indicate need for improved exit strategies and market timing.")
        
        return insights
    
    def _generate_strategic_recommendations(self, portfolio: PortfolioMetrics, trends: List[MarketTrend], risk: Dict[str, Any]) -> List[Dict[str, str]]:
        """Generate strategic recommendations for executives."""
        recommendations = []
        
        # Growth strategy
        if portfolio.roi_percentage > 20 and portfolio.success_rate > 60:
            recommendations.append({
                "category": "Growth Strategy",
                "recommendation": "Scale successful investment approach with increased capital allocation",
                "rationale": "Strong performance metrics indicate proven strategy ready for expansion",
                "timeline": "Next quarter",
                "impact": "HIGH"
            })
        
        # Market expansion
        growing_trends = [t for t in trends if t.trend_direction == "up" and t.trend_strength > 0.6]
        if growing_trends and len(growing_trends) > len([t for t in trends if any(d.get('niche') == t.niche for d in [])]):
            top_trend = growing_trends[0]
            recommendations.append({
                "category": "Market Expansion",
                "recommendation": f"Enter {top_trend.niche} market segment",
                "rationale": f"Strong growth trend ({top_trend.trend_strength:.0%}) with limited current exposure",
                "timeline": "Next 6 months",
                "impact": "MEDIUM"
            })
        
        # Risk optimization
        if risk.get('average_risk_score', 0.5) > 0.6:
            recommendations.append({
                "category": "Risk Management",
                "recommendation": "Implement risk reduction strategy through portfolio rebalancing",
                "rationale": "Current risk levels exceed optimal thresholds for sustainable growth",
                "timeline": "Immediate",
                "impact": "HIGH"
            })
        
        # Operational efficiency
        if portfolio.avg_holding_period > 300:
            recommendations.append({
                "category": "Operational Efficiency",
                "recommendation": "Develop systematic exit strategy for long-held assets",
                "rationale": "Improve capital velocity and reinvestment opportunities",
                "timeline": "Next quarter",
                "impact": "MEDIUM"
            })
        
        return recommendations
    
    def _generate_market_outlook(self, trends: List[MarketTrend]) -> Dict[str, Any]:
        """Generate market outlook summary."""
        if not trends:
            return {"status": "insufficient_data"}
        
        growing_markets = [t for t in trends if t.trend_direction == "up"]
        stable_markets = [t for t in trends if t.trend_direction == "stable"]
        declining_markets = [t for t in trends if t.trend_direction == "down"]
        
        overall_sentiment = "POSITIVE" if len(growing_markets) > len(declining_markets) else \
                           "NEGATIVE" if len(declining_markets) > len(growing_markets) else "NEUTRAL"
        
        return {
            "overall_sentiment": overall_sentiment,
            "growing_sectors": len(growing_markets),
            "stable_sectors": len(stable_markets),
            "declining_sectors": len(declining_markets),
            "top_opportunities": [t.niche for t in sorted(growing_markets, key=lambda x: x.trend_strength, reverse=True)[:3]],
            "sectors_to_watch": [t.niche for t in declining_markets[:2]],
            "market_confidence": self._calculate_market_confidence(trends)
        }
    
    def _calculate_market_confidence(self, trends: List[MarketTrend]) -> str:
        """Calculate overall market confidence level."""
        if not trends:
            return "LOW"
        
        avg_success_rate = sum(t.success_rate for t in trends) / len(trends)
        growing_trend_strength = sum(t.trend_strength for t in trends if t.trend_direction == "up")
        
        confidence_score = (avg_success_rate + growing_trend_strength) / 2
        
        if confidence_score > 0.7:
            return "HIGH"
        elif confidence_score > 0.4:
            return "MEDIUM"
        else:
            return "LOW"
    
    def generate_detailed_analytics_report(self, domains_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate detailed analytics report with comprehensive metrics."""
        # Core analytics
        portfolio_metrics = self.analytics.analyze_portfolio_performance(domains_data)
        risk_analysis = self.analytics.analyze_risk_distribution(domains_data)
        market_trends = self.analytics.analyze_market_trends(domains_data)
        
        # Domain-level analysis
        domain_performances = [self.analytics.analyze_domain_performance(d) for d in domains_data]
        
        # Performance segmentation
        performance_segments = self._segment_performance(domain_performances)
        
        # Trend analysis
        trend_analysis = self._analyze_performance_trends(domains_data)
        
        # Predictive insights
        predictive_insights = self._generate_predictive_insights(domains_data, market_trends)
        
        return {
            "report_type": "Detailed Analytics",
            "generated_at": datetime.now().isoformat(),
            "portfolio_overview": asdict(portfolio_metrics),
            "risk_analysis": risk_analysis,
            "market_trends": [asdict(t) for t in market_trends],
            "domain_performances": [asdict(p) for p in domain_performances],
            "performance_segments": performance_segments,
            "trend_analysis": trend_analysis,
            "predictive_insights": predictive_insights,
            "benchmarking": self._generate_benchmarking_data(portfolio_metrics),
            "optimization_opportunities": self._identify_optimization_opportunities(domains_data)
        }
    
    def _segment_performance(self, performances: List[DomainPerformance]) -> Dict[str, Any]:
        """Segment domains by performance characteristics."""
        if not performances:
            return {}
        
        # Performance tiers
        star_performers = [p for p in performances if p.roi_percentage > 50]
        solid_performers = [p for p in performances if 10 <= p.roi_percentage <= 50]
        underperformers = [p for p in performances if p.roi_percentage < 10]
        
        # Risk-return segments
        high_risk_high_return = [p for p in performances if p.risk_score > 0.6 and p.roi_percentage > 20]
        low_risk_steady_return = [p for p in performances if p.risk_score < 0.4 and p.roi_percentage > 5]
        
        return {
            "performance_tiers": {
                "star_performers": {"count": len(star_performers), "avg_roi": sum(p.roi_percentage for p in star_performers) / len(star_performers) if star_performers else 0},
                "solid_performers": {"count": len(solid_performers), "avg_roi": sum(p.roi_percentage for p in solid_performers) / len(solid_performers) if solid_performers else 0},
                "underperformers": {"count": len(underperformers), "avg_roi": sum(p.roi_percentage for p in underperformers) / len(underperformers) if underperformers else 0}
            },
            "risk_return_segments": {
                "high_risk_high_return": len(high_risk_high_return),
                "low_risk_steady_return": len(low_risk_steady_return),
                "balanced": len(performances) - len(high_risk_high_return) - len(low_risk_steady_return)
            }
        }
    
    def _analyze_performance_trends(self, domains_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze performance trends over time."""
        if not domains_data:
            return {}
        
        # Group by time periods
        monthly_performance = defaultdict(list)
        for domain in domains_data:
            if domain.get('purchase_date'):
                purchase_date = datetime.fromisoformat(domain['purchase_date'])
                month_key = purchase_date.strftime('%Y-%m')
                roi = domain.get('roi_percentage', 0)
                monthly_performance[month_key].append(roi)
        
        # Calculate trend metrics
        monthly_avg_roi = {month: sum(rois) / len(rois) for month, rois in monthly_performance.items()}
        
        # Trend direction
        recent_months = sorted(monthly_avg_roi.keys())[-3:] if len(monthly_avg_roi) >= 3 else sorted(monthly_avg_roi.keys())
        trend_direction = "improving" if len(recent_months) >= 2 and monthly_avg_roi[recent_months[-1]] > monthly_avg_roi[recent_months[0]] else "stable"
        
        return {
            "monthly_performance": monthly_avg_roi,
            "trend_direction": trend_direction,
            "performance_volatility": self._calculate_performance_volatility(list(monthly_avg_roi.values())),
            "best_month": max(monthly_avg_roi.items(), key=lambda x: x[1]) if monthly_avg_roi else None,
            "worst_month": min(monthly_avg_roi.items(), key=lambda x: x[1]) if monthly_avg_roi else None
        }
    
    def _calculate_performance_volatility(self, monthly_rois: List[float]) -> str:
        """Calculate performance volatility."""
        if len(monthly_rois) < 2:
            return "insufficient_data"
        
        import statistics
        std_dev = statistics.stdev(monthly_rois)
        
        if std_dev < 10:
            return "low"
        elif std_dev < 25:
            return "moderate"
        else:
            return "high"
    
    def _generate_predictive_insights(self, domains_data: List[Dict[str, Any]], trends: List[MarketTrend]) -> Dict[str, Any]:
        """Generate predictive insights for future performance."""
        # Market momentum
        growing_niches = [t.niche for t in trends if t.trend_direction == "up"]
        declining_niches = [t.niche for t in trends if t.trend_direction == "down"]
        
        # Portfolio positioning
        current_niches = set(d.get('niche', 'general') for d in domains_data)
        well_positioned = len(current_niches.intersection(set(growing_niches)))
        at_risk = len(current_niches.intersection(set(declining_niches)))
        
        # Future outlook
        if well_positioned > at_risk:
            outlook = "POSITIVE"
        elif at_risk > well_positioned:
            outlook = "CAUTIOUS"
        else:
            outlook = "NEUTRAL"
        
        return {
            "market_momentum": "positive" if len(growing_niches) > len(declining_niches) else "negative",
            "portfolio_positioning": {
                "well_positioned_niches": well_positioned,
                "at_risk_niches": at_risk,
                "neutral_niches": len(current_niches) - well_positioned - at_risk
            },
            "future_outlook": outlook,
            "recommended_actions": self._generate_predictive_actions(outlook, growing_niches, declining_niches),
            "confidence_level": "medium"  # Could be enhanced with ML models
        }
    
    def _generate_predictive_actions(self, outlook: str, growing_niches: List[str], declining_niches: List[str]) -> List[str]:
        """Generate predictive action recommendations."""
        actions = []
        
        if outlook == "POSITIVE":
            actions.append("Continue current investment strategy with potential for increased allocation")
            if growing_niches:
                actions.append(f"Consider expanding exposure to {', '.join(growing_niches[:2])} sectors")
        
        elif outlook == "CAUTIOUS":
            actions.append("Review portfolio for risk reduction opportunities")
            if declining_niches:
                actions.append(f"Consider reducing exposure to {', '.join(declining_niches[:2])} sectors")
        
        else:  # NEUTRAL
            actions.append("Maintain current strategy while monitoring market developments")
            actions.append("Focus on optimization of existing holdings")
        
        return actions
    
    def _generate_benchmarking_data(self, portfolio: PortfolioMetrics) -> Dict[str, Any]:
        """Generate benchmarking data against industry standards."""
        # Industry benchmarks (these would typically come from external data)
        industry_benchmarks = {
            "average_roi": 15.0,
            "average_success_rate": 45.0,
            "average_holding_period": 180,
            "top_quartile_roi": 35.0,
            "median_roi": 12.0
        }
        
        return {
            "vs_industry_average": {
                "roi_performance": "outperforming" if portfolio.roi_percentage > industry_benchmarks["average_roi"] else "underperforming",
                "success_rate_performance": "above_average" if portfolio.success_rate > industry_benchmarks["average_success_rate"] else "below_average",
                "efficiency_rating": "efficient" if portfolio.avg_holding_period < industry_benchmarks["average_holding_period"] else "slow"
            },
            "percentile_ranking": {
                "roi_percentile": min(95, max(5, (portfolio.roi_percentage / industry_benchmarks["top_quartile_roi"]) * 75)),
                "overall_performance": "top_quartile" if portfolio.roi_percentage > industry_benchmarks["top_quartile_roi"] else "above_median" if portfolio.roi_percentage > industry_benchmarks["median_roi"] else "below_median"
            },
            "industry_benchmarks": industry_benchmarks
        }
    
    def _identify_optimization_opportunities(self, domains_data: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Identify specific optimization opportunities."""
        opportunities = []
        
        # Underperforming domains
        underperformers = [d for d in domains_data if d.get('roi_percentage', 0) < 5]
        if underperformers:
            opportunities.append({
                "type": "Performance Optimization",
                "description": f"{len(underperformers)} domains showing poor performance",
                "action": "Review for optimization or divestiture",
                "potential_impact": "5-15% portfolio ROI improvement"
            })
        
        # Long-held domains
        long_held = [d for d in domains_data if self._calculate_holding_days(d) > 365]
        if long_held:
            opportunities.append({
                "type": "Liquidity Optimization",
                "description": f"{len(long_held)} domains held over 1 year",
                "action": "Evaluate for sale to improve capital turnover",
                "potential_impact": "Improved cash flow and reinvestment opportunities"
            })
        
        # High-risk domains
        high_risk = [d for d in domains_data if d.get('risk_score', 0.5) > 0.7]
        if high_risk:
            opportunities.append({
                "type": "Risk Optimization",
                "description": f"{len(high_risk)} high-risk domains in portfolio",
                "action": "Consider risk mitigation or strategic sale",
                "potential_impact": "Improved risk-adjusted returns"
            })
        
        return opportunities
    
    def _calculate_holding_days(self, domain: Dict[str, Any]) -> int:
        """Calculate holding period in days."""
        if not domain.get('purchase_date'):
            return 0
        
        purchase_date = datetime.fromisoformat(domain['purchase_date'])
        end_date = datetime.fromisoformat(domain.get('sale_date', datetime.now().isoformat()))
        return (end_date - purchase_date).days
    
    def _get_reporting_period(self, domains_data: List[Dict[str, Any]]) -> Dict[str, str]:
        """Get reporting period from domain data."""
        if not domains_data:
            return {"start": "N/A", "end": "N/A"}
        
        dates = [d.get('purchase_date') for d in domains_data if d.get('purchase_date')]
        if not dates:
            return {"start": "N/A", "end": "N/A"}
        
        start_date = min(dates)
        end_date = datetime.now().isoformat()
        
        return {"start": start_date, "end": end_date}

    def generate_comprehensive_portfolio_report(self, portfolio_data: List[Dict[str, Any]],
                                              include_charts: bool = True) -> Dict[str, Any]:
        """Generate comprehensive portfolio report with all analytics and visualizations."""
        # Executive summary
        executive_summary = self.generate_executive_summary(portfolio_data)

        # Detailed analytics
        portfolio_optimization = self.analytics.analyze_portfolio_optimization(portfolio_data)
        market_opportunities = self.analytics.analyze_market_opportunities(portfolio_data)

        # Performance analysis by domain
        domain_performances = []
        for domain_data in portfolio_data:
            performance = self.analytics.analyze_domain_performance(domain_data)
            domain_performances.append(asdict(performance))

        # Generate charts if requested
        charts = {}
        if include_charts:
            charts = {
                'portfolio_overview': self._generate_portfolio_overview_chart(portfolio_data),
                'roi_trend': self._generate_roi_trend_chart(portfolio_data),
                'risk_distribution': self._generate_risk_distribution_chart(portfolio_data),
                'niche_performance': self._generate_niche_performance_chart(portfolio_data)
            }

        # Generate recommendations
        comprehensive_recommendations = self._generate_comprehensive_recommendations(
            executive_summary, portfolio_optimization, market_opportunities
        )

        return {
            'report_type': 'Comprehensive Portfolio Report',
            'generated_at': datetime.utcnow().isoformat(),
            'executive_summary': executive_summary,
            'portfolio_optimization': portfolio_optimization,
            'market_opportunities': market_opportunities,
            'domain_performances': domain_performances,
            'charts': charts,
            'comprehensive_recommendations': comprehensive_recommendations,
            'report_metadata': {
                'total_domains': len(portfolio_data),
                'analysis_depth': 'comprehensive',
                'confidence_score': self._calculate_report_confidence(portfolio_data)
            }
        }

    def _generate_comprehensive_recommendations(self, executive_summary: Dict[str, Any],
                                              portfolio_optimization: Dict[str, Any],
                                              market_opportunities: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate comprehensive recommendations based on all analyses."""
        recommendations = []

        # Portfolio optimization recommendations
        if 'optimization_recommendations' in portfolio_optimization:
            for rec in portfolio_optimization['optimization_recommendations']:
                recommendations.append({
                    'category': 'Portfolio Optimization',
                    'priority': 'High',
                    'recommendation': rec,
                    'expected_impact': 'Improved risk-adjusted returns'
                })

        # Market opportunity recommendations
        if 'recommended_opportunities' in market_opportunities:
            for opp in market_opportunities['recommended_opportunities'][:3]:  # Top 3
                recommendations.append({
                    'category': 'Market Opportunity',
                    'priority': 'Medium',
                    'recommendation': f"Consider investing in {opp.get('niche', 'identified')} niche",
                    'expected_impact': 'Portfolio diversification and growth'
                })

        # Risk management recommendations
        recommendations.append({
            'category': 'Risk Management',
            'priority': 'High',
            'recommendation': 'Implement regular portfolio rebalancing',
            'expected_impact': 'Reduced portfolio volatility'
        })

        return recommendations

    def _calculate_report_confidence(self, portfolio_data: List[Dict[str, Any]]) -> float:
        """Calculate confidence score for the report based on data quality."""
        if not portfolio_data:
            return 0.0

        # Factors affecting confidence
        data_completeness = sum(1 for d in portfolio_data if all(
            key in d for key in ['domain', 'purchase_price', 'purchase_date']
        )) / len(portfolio_data)

        portfolio_size_factor = min(len(portfolio_data) / 10, 1.0)  # Max confidence at 10+ domains

        # Time factor (more recent data = higher confidence)
        recent_data = sum(1 for d in portfolio_data
                         if d.get('purchase_date') and
                         (datetime.utcnow() - datetime.fromisoformat(d['purchase_date'].replace('Z', '+00:00'))).days < 365
                         ) / len(portfolio_data)

        confidence = (data_completeness * 0.5 + portfolio_size_factor * 0.3 + recent_data * 0.2)
        return min(confidence, 1.0)

# Import defaultdict for the reporting module
from collections import defaultdict
