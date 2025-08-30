# app/core/competitive_analysis.py
"""
Competitive analysis and market intelligence for domain investments.
Analyzes competitor domains, market positioning, and optimization opportunities.
"""

from __future__ import annotations
from typing import Dict, Any, List, Tuple, Optional
from collections import defaultdict
from statistics import mean, median
import re
import difflib
from dataclasses import dataclass

@dataclass
class CompetitorDomain:
    """Represents a competitor domain with its metrics."""
    domain: str
    dr: float
    da: float
    organic_traffic: float
    backlinks: int
    ref_domains: int
    price: Optional[float] = None
    similarity_score: float = 0.0

class CompetitiveAnalyzer:
    """Analyzes competitive landscape for domain investments."""
    
    def __init__(self):
        self.industry_keywords = {
            "ecommerce": ["shop", "store", "buy", "sale", "cart", "market"],
            "saas": ["app", "software", "tool", "platform", "api", "cloud"],
            "finance": ["bank", "loan", "credit", "invest", "money", "finance"],
            "health": ["health", "medical", "doctor", "clinic", "wellness"],
            "real_estate": ["property", "real", "estate", "home", "house", "rent"],
            "education": ["learn", "course", "school", "education", "training"],
            "tech": ["tech", "ai", "data", "digital", "cyber", "innovation"]
        }
    
    def analyze_competitive_landscape(self, target_domain: str, 
                                    competitor_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Comprehensive competitive analysis for a target domain."""
        
        # Parse target domain
        target_name = target_domain.split(".")[0]
        target_tld = target_domain.split(".")[-1]
        
        # Find similar domains
        competitors = self._find_similar_domains(target_domain, competitor_data)
        
        # Categorize by industry
        industry = self._detect_industry(target_name)
        
        # Analyze market positioning
        positioning = self._analyze_market_positioning(target_domain, competitors)
        
        # Calculate competitive gaps
        gaps = self._identify_competitive_gaps(target_domain, competitors)
        
        # Generate competitive insights
        insights = self._generate_competitive_insights(target_domain, competitors, positioning)
        
        return {
            "target_domain": target_domain,
            "industry": industry,
            "total_competitors": len(competitors),
            "direct_competitors": len([c for c in competitors if c.similarity_score > 0.7]),
            "market_positioning": positioning,
            "competitive_gaps": gaps,
            "top_competitors": [
                {
                    "domain": c.domain,
                    "similarity": c.similarity_score,
                    "dr": c.dr,
                    "organic_traffic": c.organic_traffic,
                    "competitive_advantage": self._calculate_advantage(target_domain, c)
                }
                for c in competitors[:5]
            ],
            "insights": insights,
            "recommendations": self._generate_recommendations(target_domain, competitors, gaps)
        }
    
    def _find_similar_domains(self, target_domain: str, 
                            competitor_data: List[Dict[str, Any]]) -> List[CompetitorDomain]:
        """Find domains similar to the target domain."""
        target_name = target_domain.split(".")[0].lower()
        target_tld = target_domain.split(".")[-1].lower()
        
        competitors = []
        
        for data in competitor_data:
            domain = data.get("domain", "")
            if not domain or domain.lower() == target_domain.lower():
                continue
            
            competitor_name = domain.split(".")[0].lower()
            competitor_tld = domain.split(".")[-1].lower()
            
            # Calculate similarity score
            similarity = self._calculate_domain_similarity(target_name, competitor_name, target_tld, competitor_tld)
            
            if similarity > 0.3:  # Only include reasonably similar domains
                competitor = CompetitorDomain(
                    domain=domain,
                    dr=float(data.get("dr", 0)),
                    da=float(data.get("da", 0)),
                    organic_traffic=float(data.get("organic_traffic", 0)),
                    backlinks=int(data.get("backlinks", 0)),
                    ref_domains=int(data.get("ref_domains", 0)),
                    price=data.get("price"),
                    similarity_score=similarity
                )
                competitors.append(competitor)
        
        # Sort by similarity score
        competitors.sort(key=lambda x: x.similarity_score, reverse=True)
        return competitors[:20]  # Return top 20 most similar
    
    def _calculate_domain_similarity(self, name1: str, name2: str, tld1: str, tld2: str) -> float:
        """Calculate similarity between two domains."""
        # Name similarity using sequence matcher
        name_sim = difflib.SequenceMatcher(None, name1, name2).ratio()
        
        # TLD similarity
        tld_sim = 1.0 if tld1 == tld2 else 0.5
        
        # Keyword overlap
        keywords1 = self._extract_keywords(name1)
        keywords2 = self._extract_keywords(name2)
        
        if keywords1 and keywords2:
            common_keywords = set(keywords1) & set(keywords2)
            keyword_sim = len(common_keywords) / max(len(keywords1), len(keywords2))
        else:
            keyword_sim = 0.0
        
        # Weighted combination
        return (name_sim * 0.5 + tld_sim * 0.2 + keyword_sim * 0.3)
    
    def _extract_keywords(self, domain_name: str) -> List[str]:
        """Extract meaningful keywords from domain name."""
        # Remove common separators and numbers
        cleaned = re.sub(r'[0-9\-_]', ' ', domain_name.lower())
        
        # Split into potential words
        words = cleaned.split()
        
        # Filter out very short words (likely not meaningful)
        keywords = [word for word in words if len(word) > 2]
        
        return keywords
    
    def _detect_industry(self, domain_name: str) -> str:
        """Detect the industry/niche of a domain."""
        domain_lower = domain_name.lower()
        
        industry_scores = {}
        for industry, keywords in self.industry_keywords.items():
            score = sum(1 for keyword in keywords if keyword in domain_lower)
            if score > 0:
                industry_scores[industry] = score
        
        if industry_scores:
            return max(industry_scores.items(), key=lambda x: x[1])[0]
        else:
            return "general"
    
    def _analyze_market_positioning(self, target_domain: str, 
                                  competitors: List[CompetitorDomain]) -> Dict[str, Any]:
        """Analyze market positioning relative to competitors."""
        if not competitors:
            return {"position": "undefined", "percentile": 50}
        
        # For now, assume target domain has basic metrics (could be enhanced with actual data)
        target_metrics = {
            "dr": 20,  # Placeholder - would come from actual domain data
            "da": 25,
            "organic_traffic": 100,
            "backlinks": 50
        }
        
        # Calculate percentiles
        positioning = {}
        for metric in ["dr", "da", "organic_traffic", "backlinks"]:
            values = [getattr(c, metric) for c in competitors if hasattr(c, metric)]
            if values:
                target_value = target_metrics[metric]
                below_target = sum(1 for v in values if v < target_value)
                percentile = (below_target / len(values)) * 100
                positioning[f"{metric}_percentile"] = round(percentile, 1)
        
        # Overall positioning
        avg_percentile = mean(positioning.values()) if positioning else 50
        if avg_percentile >= 80:
            position = "leader"
        elif avg_percentile >= 60:
            position = "strong"
        elif avg_percentile >= 40:
            position = "average"
        else:
            position = "challenger"
        
        return {
            "position": position,
            "overall_percentile": round(avg_percentile, 1),
            "metric_percentiles": positioning
        }
    
    def _identify_competitive_gaps(self, target_domain: str, 
                                 competitors: List[CompetitorDomain]) -> Dict[str, Any]:
        """Identify gaps and opportunities in the competitive landscape."""
        if not competitors:
            return {"gaps": [], "opportunities": []}
        
        gaps = []
        opportunities = []
        
        # Authority gap analysis
        top_competitors_dr = [c.dr for c in competitors[:5]]
        if top_competitors_dr:
            avg_competitor_dr = mean(top_competitors_dr)
            if avg_competitor_dr > 30:  # Assuming target has lower DR
                gaps.append({
                    "type": "authority_gap",
                    "description": f"Top competitors have average DR of {avg_competitor_dr:.1f}",
                    "impact": "high",
                    "action": "Focus on link building and domain authority improvement"
                })
        
        # Traffic gap analysis
        top_traffic = [c.organic_traffic for c in competitors[:5] if c.organic_traffic > 0]
        if top_traffic:
            avg_traffic = mean(top_traffic)
            if avg_traffic > 1000:  # Significant traffic gap
                gaps.append({
                    "type": "traffic_gap",
                    "description": f"Top competitors get {avg_traffic:.0f} avg organic visitors",
                    "impact": "high",
                    "action": "Develop SEO content strategy and optimize for target keywords"
                })
        
        # TLD opportunity analysis
        target_tld = target_domain.split(".")[-1]
        competitor_tlds = [c.domain.split(".")[-1] for c in competitors]
        tld_distribution = defaultdict(int)
        for tld in competitor_tlds:
            tld_distribution[tld] += 1
        
        if target_tld not in tld_distribution or tld_distribution[target_tld] < 3:
            opportunities.append({
                "type": "tld_opportunity",
                "description": f"Limited competition in .{target_tld} space",
                "potential": "medium",
                "action": f"Leverage .{target_tld} advantage in branding and marketing"
            })
        
        # Niche opportunity analysis
        target_keywords = self._extract_keywords(target_domain.split(".")[0])
        competitor_keywords = []
        for c in competitors[:10]:
            competitor_keywords.extend(self._extract_keywords(c.domain.split(".")[0]))
        
        unique_keywords = set(target_keywords) - set(competitor_keywords)
        if unique_keywords:
            opportunities.append({
                "type": "keyword_opportunity",
                "description": f"Unique keyword positioning: {', '.join(list(unique_keywords)[:3])}",
                "potential": "medium",
                "action": "Develop content around unique keyword themes"
            })
        
        return {
            "gaps": gaps,
            "opportunities": opportunities,
            "gap_count": len(gaps),
            "opportunity_count": len(opportunities)
        }
    
    def _generate_competitive_insights(self, target_domain: str, 
                                     competitors: List[CompetitorDomain],
                                     positioning: Dict[str, Any]) -> List[str]:
        """Generate actionable competitive insights."""
        insights = []
        
        if not competitors:
            insights.append("Limited competitive data available - consider this a potential blue ocean opportunity")
            return insights
        
        # Market saturation insight
        if len(competitors) > 15:
            insights.append("High market saturation detected - differentiation will be crucial for success")
        elif len(competitors) < 5:
            insights.append("Low competition environment - good opportunity for market entry")
        
        # Authority insights
        high_authority_competitors = [c for c in competitors if c.dr > 50]
        if high_authority_competitors:
            insights.append(f"{len(high_authority_competitors)} high-authority competitors detected - expect strong SEO competition")
        
        # Traffic insights
        high_traffic_competitors = [c for c in competitors if c.organic_traffic > 5000]
        if high_traffic_competitors:
            insights.append(f"Top competitors driving significant organic traffic - SEO potential is validated")
        
        # Pricing insights
        priced_competitors = [c for c in competitors if c.price]
        if len(priced_competitors) >= 3:
            avg_price = mean([c.price for c in priced_competitors])
            insights.append(f"Average competitor domain price: ${avg_price:.0f} - use for benchmark pricing")
        
        # Positioning insight
        position = positioning.get("position", "average")
        if position == "challenger":
            insights.append("Currently positioned below market average - focus on building authority and traffic")
        elif position == "leader":
            insights.append("Strong competitive position - maintain advantage through continued optimization")
        
        return insights
    
    def _calculate_advantage(self, target_domain: str, competitor: CompetitorDomain) -> str:
        """Calculate competitive advantage/disadvantage vs specific competitor."""
        
        # This would be enhanced with actual target domain metrics
        target_dr = 20  # Placeholder
        
        if competitor.dr > target_dr + 20:
            return "strong_disadvantage"
        elif competitor.dr > target_dr + 10:
            return "moderate_disadvantage"
        elif competitor.dr < target_dr - 10:
            return "moderate_advantage"
        elif competitor.dr < target_dr - 20:
            return "strong_advantage"
        else:
            return "comparable"
    
    def _generate_recommendations(self, target_domain: str, 
                                competitors: List[CompetitorDomain],
                                gaps: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations based on competitive analysis."""
        recommendations = []
        
        if not competitors:
            recommendations.append("Conduct broader market research to identify competitive landscape")
            return recommendations
        
        # Authority building recommendations
        authority_gaps = [g for g in gaps.get("gaps", []) if g["type"] == "authority_gap"]
        if authority_gaps:
            recommendations.append("Prioritize link building campaign to close domain authority gap")
            recommendations.append("Consider guest posting and digital PR to build high-quality backlinks")
        
        # Traffic building recommendations
        traffic_gaps = [g for g in gaps.get("gaps", []) if g["type"] == "traffic_gap"]
        if traffic_gaps:
            recommendations.append("Develop comprehensive SEO content strategy targeting competitor keywords")
            recommendations.append("Analyze top competitor content to identify content gaps and opportunities")
        
        # Opportunity-based recommendations
        opportunities = gaps.get("opportunities", [])
        for opp in opportunities:
            if opp["type"] == "tld_opportunity":
                recommendations.append(f"Leverage TLD advantage in branding and positioning strategy")
            elif opp["type"] == "keyword_opportunity":
                recommendations.append("Develop unique content around identified keyword opportunities")
        
        # General competitive recommendations
        if len(competitors) > 10:
            recommendations.append("Consider niche specialization to differentiate from saturated market")
        
        # Top competitor analysis recommendation
        top_competitor = competitors[0] if competitors else None
        if top_competitor and top_competitor.dr > 40:
            recommendations.append(f"Study {top_competitor.domain}'s backlink profile for link building opportunities")
        
        return recommendations


class ROIOptimizer:
    """Optimize ROI for domain investment portfolios."""
    
    def optimize_portfolio_roi(self, domains: List[Dict[str, Any]], 
                              budget: float, max_risk: float = 0.6) -> Dict[str, Any]:
        """Optimize portfolio allocation for maximum ROI given constraints."""
        
        # Calculate ROI metrics for each domain
        domain_metrics = []
        for domain in domains:
            metrics = self._calculate_domain_roi_metrics(domain)
            if metrics["expected_roi"] > 0:  # Only consider positive ROI domains
                domain_metrics.append({**domain, **metrics})
        
        if not domain_metrics:
            return {"error": "No viable domains with positive expected ROI"}
        
        # Sort by risk-adjusted return
        domain_metrics.sort(key=lambda x: x["risk_adjusted_return"], reverse=True)
        
        # Portfolio optimization using simple greedy approach
        # (In production, would use more sophisticated portfolio optimization)
        selected_domains = []
        remaining_budget = budget
        total_expected_return = 0
        weighted_risk = 0
        
        for domain in domain_metrics:
            investment = domain.get("asking_price", domain.get("predicted_value", 1000))
            
            if investment <= remaining_budget:
                # Check if adding this domain keeps portfolio risk within limits
                new_weighted_risk = self._calculate_portfolio_risk(
                    selected_domains + [domain], budget
                )
                
                if new_weighted_risk <= max_risk:
                    selected_domains.append(domain)
                    remaining_budget -= investment
                    total_expected_return += domain["expected_return"]
                    weighted_risk = new_weighted_risk
        
        # Calculate portfolio metrics
        total_invested = budget - remaining_budget
        portfolio_roi = (total_expected_return / total_invested) if total_invested > 0 else 0
        
        return {
            "total_budget": budget,
            "allocated_budget": total_invested,
            "remaining_budget": remaining_budget,
            "selected_domains": len(selected_domains),
            "expected_portfolio_return": round(total_expected_return, 2),
            "expected_portfolio_roi": round(portfolio_roi * 100, 2),  # As percentage
            "portfolio_risk_score": round(weighted_risk, 3),
            "domain_allocation": [
                {
                    "domain": d["domain"],
                    "investment": d.get("asking_price", d.get("predicted_value", 1000)),
                    "expected_return": d["expected_return"],
                    "risk_score": d["risk_score"],
                    "allocation_percentage": round(
                        (d.get("asking_price", d.get("predicted_value", 1000)) / total_invested) * 100, 1
                    )
                }
                for d in selected_domains
            ],
            "recommendations": self._generate_portfolio_recommendations(selected_domains, weighted_risk)
        }
    
    def _calculate_domain_roi_metrics(self, domain: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate ROI metrics for a single domain."""
        
        predicted_value = domain.get("predicted_value", 0)
        asking_price = domain.get("asking_price", predicted_value)
        time_to_sell = domain.get("expected_months_to_sell", 6)
        
        # Calculate expected return
        if asking_price > 0:
            gross_return = predicted_value - asking_price
            # Account for time value and holding costs
            monthly_cost = asking_price * 0.01  # 1% monthly holding cost
            holding_costs = monthly_cost * time_to_sell
            net_return = gross_return - holding_costs
            
            roi = net_return / asking_price
            annualized_roi = (roi * 12) / time_to_sell  # Annualized
            
        else:
            roi = 0
            annualized_roi = 0
            net_return = 0
        
        # Calculate risk score (simplified)
        risk_factors = [
            domain.get("spam_pct", 0) / 100,  # Spam risk
            1.0 - min(domain.get("dr", 0) / 100, 1.0),  # Authority risk
            max(0, (asking_price - predicted_value) / predicted_value) if predicted_value > 0 else 0.5,  # Valuation risk
        ]
        
        risk_score = min(1.0, mean(risk_factors))
        
        # Risk-adjusted return
        risk_adjusted_return = annualized_roi * (1 - risk_score)
        
        return {
            "expected_return": round(net_return, 2),
            "expected_roi": round(roi * 100, 2),  # As percentage
            "annualized_roi": round(annualized_roi * 100, 2),
            "risk_score": round(risk_score, 3),
            "risk_adjusted_return": round(risk_adjusted_return * 100, 2),
            "time_to_sell": time_to_sell
        }
    
    def _calculate_portfolio_risk(self, domains: List[Dict[str, Any]], total_budget: float) -> float:
        """Calculate weighted portfolio risk."""
        if not domains:
            return 0.0
        
        total_investment = sum(
            d.get("asking_price", d.get("predicted_value", 1000)) 
            for d in domains
        )
        
        if total_investment == 0:
            return 0.0
        
        weighted_risk = 0
        for domain in domains:
            investment = domain.get("asking_price", domain.get("predicted_value", 1000))
            weight = investment / total_investment
            risk = domain.get("risk_score", 0.5)
            weighted_risk += weight * risk
        
        return weighted_risk
    
    def _generate_portfolio_recommendations(self, selected_domains: List[Dict[str, Any]], 
                                          risk_score: float) -> List[str]:
        """Generate portfolio optimization recommendations."""
        recommendations = []
        
        if not selected_domains:
            return ["No domains selected - consider expanding criteria or increasing budget"]
        
        # Risk recommendations
        if risk_score > 0.7:
            recommendations.append("HIGH RISK PORTFOLIO: Consider reducing position sizes or excluding highest-risk domains")
        elif risk_score > 0.5:
            recommendations.append("MODERATE RISK: Monitor portfolio closely and consider diversification")
        else:
            recommendations.append("LOW-MODERATE RISK: Well-balanced portfolio with acceptable risk levels")
        
        # Diversification recommendations
        tlds = set(d["domain"].split(".")[-1] for d in selected_domains)
        if len(tlds) < 3 and len(selected_domains) > 3:
            recommendations.append("Consider diversifying across more TLDs to reduce concentration risk")
        
        # Performance recommendations
        avg_roi = mean([d.get("expected_roi", 0) for d in selected_domains])
        if avg_roi < 20:
            recommendations.append("Portfolio ROI below target - consider higher-return opportunities or reduce costs")
        elif avg_roi > 50:
            recommendations.append("High expected returns - verify assumptions and consider risk factors")
        
        return recommendations