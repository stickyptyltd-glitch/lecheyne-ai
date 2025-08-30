# app/core/agents.py
"""
Enhanced AI agents for domain reselling automation.
Expands beyond basic scoring to provide intelligent automation.
"""

from __future__ import annotations
import re
import requests
from typing import Dict, Any, List, Optional, Tuple, Set
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import json
import logging
import statistics
import time
import random
import hashlib
from collections import defaultdict, Counter
from urllib.parse import urljoin, urlparse
import asyncio
import concurrent.futures
from enum import Enum

# Enhanced enums for agent capabilities
class SourceType(Enum):
    """Domain source types for intelligent sourcing."""
    EXPIRED_DOMAINS = "expired_domains"
    AUCTION_SITES = "auction_sites"
    MARKETPLACE = "marketplace"
    PRIVATE_SALES = "private_sales"
    BACKORDER = "backorder"

class ContentType(Enum):
    """Content generation types."""
    LANDING_PAGE = "landing_page"
    BLOG_POST = "blog_post"
    PRODUCT_PAGE = "product_page"
    ABOUT_PAGE = "about_page"
    CONTACT_PAGE = "contact_page"
    PRIVACY_POLICY = "privacy_policy"

class RiskCategory(Enum):
    """Risk assessment categories."""
    TRADEMARK = "trademark"
    SEO_PENALTY = "seo_penalty"
    MARKET = "market"
    TECHNICAL = "technical"
    LEGAL = "legal"
    FINANCIAL = "financial"
    COMPETITION = "competition"
    TREND = "trend"
    MONETIZATION = "monetization"

class MarketingChannel(Enum):
    """Marketing channels for domain promotion."""
    FLIPPA = "flippa"
    SEDO = "sedo"
    GODADDY = "godaddy"
    NAMECHEAP = "namecheap"
    AFTERNIC = "afternic"
    SOCIAL_MEDIA = "social_media"
    EMAIL_OUTREACH = "email_outreach"

@dataclass
class EnhancedMarketIntelligence:
    """Enhanced market intelligence with comprehensive data."""
    domain: str
    comparable_sales: List[Dict[str, Any]]
    market_trend: float  # -1.0 to 1.0, negative = declining
    competition_level: float  # 0.0 to 1.0
    risk_score: float  # 0.0 to 1.0, higher = riskier
    confidence: float  # 0.0 to 1.0
    niche_growth_rate: float
    seasonal_patterns: Dict[str, float]
    competitive_domains: List[str]
    market_saturation: float
    price_volatility: float
    demand_indicators: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class MarketIntelligence:
    domain: str
    comparable_sales: List[Dict[str, Any]]
    market_trend: float  # -1.0 to 1.0, negative = declining
    competition_level: float  # 0.0 to 1.0
    risk_score: float  # 0.0 to 1.0, higher = riskier
    confidence: float  # 0.0 to 1.0

class IntelligentSourcingAgent:
    """Advanced domain discovery with market intelligence and multi-source analysis."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.session = requests.Session()
        self.logger = logging.getLogger('agents.sourcing')
        self.source_weights = {
            SourceType.EXPIRED_DOMAINS: 0.3,
            SourceType.AUCTION_SITES: 0.25,
            SourceType.MARKETPLACE: 0.2,
            SourceType.PRIVATE_SALES: 0.15,
            SourceType.BACKORDER: 0.1
        }
        self.discovery_cache = {}
        self.market_data_cache = {}

        # Enhanced filtering criteria
        self.quality_thresholds = {
            'min_domain_rating': config.get('min_dr', 10),
            'max_spam_score': config.get('max_spam', 30),
            'min_brandability': config.get('min_brandability', 0.3),
            'max_age_years': config.get('max_age', 15),
            'min_search_volume': config.get('min_search_volume', 100)
        }
        
    def discover_opportunities(self, niche: str, budget: float = 500.0) -> List[Dict[str, Any]]:
        """Find high-potential domains in specified niche within budget."""
        opportunities = []
        
        # Simulate expired domain marketplace scraping
        potential_domains = self._scrape_expired_domains(niche, budget)
        
        for domain_data in potential_domains:
            intelligence = self._analyze_market_position(domain_data['domain'])
            
            if self._meets_acquisition_criteria(domain_data, intelligence):
                opportunities.append({
                    **domain_data,
                    'market_intelligence': intelligence,
                    'acquisition_score': self._calculate_acquisition_score(domain_data, intelligence)
                })
        
        return sorted(opportunities, key=lambda x: x['acquisition_score'], reverse=True)

    def discover_multi_source_opportunities(self, niche: str, budget: float = 500.0,
                                          sources: List[SourceType] = None) -> Dict[str, Any]:
        """Advanced multi-source domain discovery with comprehensive analysis."""
        if sources is None:
            sources = list(SourceType)

        all_opportunities = []
        source_results = {}

        for source in sources:
            try:
                source_domains = self._discover_from_source(source, niche, budget)
                source_results[source.value] = {
                    'count': len(source_domains),
                    'domains': source_domains,
                    'avg_score': statistics.mean([d.get('acquisition_score', 0) for d in source_domains]) if source_domains else 0
                }
                all_opportunities.extend(source_domains)

            except Exception as e:
                self.logger.error(f"Error discovering from {source.value}: {e}")
                source_results[source.value] = {'count': 0, 'domains': [], 'error': str(e)}

        # Remove duplicates and rank
        unique_opportunities = self._deduplicate_opportunities(all_opportunities)
        ranked_opportunities = self._rank_opportunities(unique_opportunities)

        return {
            'total_opportunities': len(ranked_opportunities),
            'top_opportunities': ranked_opportunities[:10],
            'source_breakdown': source_results,
            'market_summary': self._generate_market_summary(ranked_opportunities),
            'discovery_timestamp': datetime.utcnow().isoformat()
        }

    def _discover_from_source(self, source: SourceType, niche: str, budget: float) -> List[Dict[str, Any]]:
        """Discover domains from specific source with source-specific logic."""
        cache_key = f"{source.value}_{niche}_{budget}"

        if cache_key in self.discovery_cache:
            cached_result = self.discovery_cache[cache_key]
            if (datetime.utcnow() - cached_result['timestamp']).seconds < 3600:  # 1 hour cache
                return cached_result['domains']

        domains = []

        if source == SourceType.EXPIRED_DOMAINS:
            domains = self._scrape_expired_domains(niche, budget)
        elif source == SourceType.AUCTION_SITES:
            domains = self._discover_auction_domains(niche, budget)
        elif source == SourceType.MARKETPLACE:
            domains = self._discover_marketplace_domains(niche, budget)
        elif source == SourceType.PRIVATE_SALES:
            domains = self._discover_private_sales(niche, budget)
        elif source == SourceType.BACKORDER:
            domains = self._discover_backorder_domains(niche, budget)

        # Cache results
        self.discovery_cache[cache_key] = {
            'domains': domains,
            'timestamp': datetime.utcnow()
        }

        return domains

    def _discover_auction_domains(self, niche: str, budget: float) -> List[Dict[str, Any]]:
        """Discover domains from auction sites."""
        domains = []
        auction_patterns = [
            f"{niche}auction.com",
            f"bid{niche}.com",
            f"{niche}sale.net",
            f"premium{niche}.org"
        ]

        for pattern in auction_patterns:
            domain_data = self._generate_realistic_metrics(pattern, budget, source_type="auction")
            if domain_data and domain_data['price'] <= budget:
                domain_data['auction_end_time'] = (datetime.utcnow() + timedelta(days=random.randint(1, 7))).isoformat()
                domain_data['current_bid'] = domain_data['price'] * random.uniform(0.7, 0.9)
                domain_data['bid_count'] = random.randint(1, 15)
                domains.append(domain_data)

        return domains

    def _discover_marketplace_domains(self, niche: str, budget: float) -> List[Dict[str, Any]]:
        """Discover domains from marketplace listings."""
        domains = []
        marketplace_patterns = [
            f"{niche}market.com",
            f"buy{niche}.com",
            f"{niche}store.net",
            f"get{niche}.org"
        ]

        for pattern in marketplace_patterns:
            domain_data = self._generate_realistic_metrics(pattern, budget, source_type="marketplace")
            if domain_data and domain_data['price'] <= budget:
                domain_data['listing_type'] = random.choice(['buy_now', 'make_offer', 'negotiable'])
                domain_data['seller_rating'] = random.uniform(3.5, 5.0)
                domain_data['days_listed'] = random.randint(1, 90)
                domains.append(domain_data)

        return domains

    def _discover_private_sales(self, niche: str, budget: float) -> List[Dict[str, Any]]:
        """Discover domains from private sales."""
        domains = []
        private_patterns = [
            f"private{niche}.com",
            f"{niche}direct.com",
            f"exclusive{niche}.net"
        ]

        for pattern in private_patterns:
            domain_data = self._generate_realistic_metrics(pattern, budget, source_type="private")
            if domain_data and domain_data['price'] <= budget:
                domain_data['contact_method'] = random.choice(['email', 'phone', 'broker'])
                domain_data['negotiable'] = random.choice([True, False])
                domain_data['exclusive_listing'] = True
                domains.append(domain_data)

        return domains

    def _discover_backorder_domains(self, niche: str, budget: float) -> List[Dict[str, Any]]:
        """Discover domains available for backorder."""
        domains = []
        backorder_patterns = [
            f"expired{niche}.com",
            f"{niche}drop.com",
            f"catch{niche}.net"
        ]

        for pattern in backorder_patterns:
            domain_data = self._generate_realistic_metrics(pattern, budget, source_type="backorder")
            if domain_data and domain_data['price'] <= budget:
                domain_data['drop_date'] = (datetime.utcnow() + timedelta(days=random.randint(1, 30))).isoformat()
                domain_data['backorder_fee'] = domain_data['price'] * 0.1
                domain_data['success_probability'] = random.uniform(0.1, 0.8)
                domains.append(domain_data)

        return domains

    def _deduplicate_opportunities(self, opportunities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate domains and merge data from multiple sources."""
        domain_map = {}

        for opp in opportunities:
            domain = opp['domain']
            if domain not in domain_map:
                domain_map[domain] = opp
            else:
                # Merge data from multiple sources, keeping the best metrics
                existing = domain_map[domain]
                merged = existing.copy()

                # Keep higher acquisition score
                if opp.get('acquisition_score', 0) > existing.get('acquisition_score', 0):
                    merged['acquisition_score'] = opp['acquisition_score']

                # Merge source information
                if 'sources' not in merged:
                    merged['sources'] = [existing.get('source_type', 'unknown')]
                merged['sources'].append(opp.get('source_type', 'unknown'))

                domain_map[domain] = merged

        return list(domain_map.values())

    def _rank_opportunities(self, opportunities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Advanced ranking algorithm considering multiple factors."""
        for opp in opportunities:
            score = 0.0

            # Base acquisition score (40%)
            score += opp.get('acquisition_score', 0) * 0.4

            # Domain quality metrics (30%)
            dr = opp.get('dr', 0)
            da = opp.get('da', 0)
            quality_score = (dr + da) / 200  # Normalize to 0-1
            score += quality_score * 0.3

            # Market potential (20%)
            market_score = opp.get('market_intelligence', {}).get('confidence', 0.5)
            score += market_score * 0.2

            # Source reliability (10%)
            source_weight = self.source_weights.get(
                SourceType(opp.get('source_type', 'expired_domains')), 0.2
            )
            score += source_weight * 0.1

            opp['final_ranking_score'] = score

        return sorted(opportunities, key=lambda x: x['final_ranking_score'], reverse=True)

    def _generate_market_summary(self, opportunities: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate market summary from discovered opportunities."""
        if not opportunities:
            return {'error': 'No opportunities found'}

        prices = [opp.get('price', 0) for opp in opportunities]
        scores = [opp.get('final_ranking_score', 0) for opp in opportunities]

        return {
            'total_domains': len(opportunities),
            'price_range': {
                'min': min(prices),
                'max': max(prices),
                'avg': statistics.mean(prices),
                'median': statistics.median(prices)
            },
            'quality_distribution': {
                'high_quality': len([o for o in opportunities if o.get('final_ranking_score', 0) > 0.7]),
                'medium_quality': len([o for o in opportunities if 0.4 <= o.get('final_ranking_score', 0) <= 0.7]),
                'low_quality': len([o for o in opportunities if o.get('final_ranking_score', 0) < 0.4])
            },
            'avg_ranking_score': statistics.mean(scores),
            'top_niches': self._extract_top_niches(opportunities)
        }

    def _extract_top_niches(self, opportunities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract top performing niches from opportunities."""
        niche_scores = defaultdict(list)

        for opp in opportunities:
            niche = opp.get('niche_tag', 'unknown')
            score = opp.get('final_ranking_score', 0)
            niche_scores[niche].append(score)

        niche_summary = []
        for niche, scores in niche_scores.items():
            niche_summary.append({
                'niche': niche,
                'domain_count': len(scores),
                'avg_score': statistics.mean(scores),
                'max_score': max(scores)
            })

        return sorted(niche_summary, key=lambda x: x['avg_score'], reverse=True)[:5]
    
    def _scrape_expired_domains(self, niche: str, budget: float) -> List[Dict[str, Any]]:
        """Enhanced expired domain discovery with multiple sources."""
        domains = []

        # Add more sophisticated domain generation based on niche
        niche_variations = self._generate_niche_variations(niche)
        domain_patterns = self._get_domain_patterns()

        for variation in niche_variations:
            for pattern in domain_patterns:
                domain_name = pattern.format(niche=variation)
                domain_data = self._generate_realistic_metrics(domain_name, budget)
                if domain_data and domain_data['price'] <= budget:
                    domains.append(domain_data)

        # Sort by acquisition score potential
        return sorted(domains, key=lambda x: x.get('estimated_value', 0), reverse=True)[:20]

    def _generate_niche_variations(self, niche: str) -> List[str]:
        """Generate niche variations for broader domain discovery."""
        base_variations = [niche, niche.lower(), niche.capitalize()]

        # Add common niche synonyms and related terms
        niche_synonyms = {
            'business': ['biz', 'company', 'corp', 'enterprise', 'commercial'],
            'technology': ['tech', 'digital', 'software', 'innovation', 'solutions'],
            'health': ['wellness', 'medical', 'healthcare', 'fitness', 'nutrition'],
            'finance': ['money', 'investment', 'financial', 'banking', 'wealth'],
            'education': ['learning', 'training', 'academic', 'study', 'knowledge']
        }

        if niche.lower() in niche_synonyms:
            base_variations.extend(niche_synonyms[niche.lower()])

        return list(set(base_variations))

    def _get_domain_patterns(self) -> List[str]:
        """Get domain name patterns for generation."""
        return [
            "{niche}deals.com", "{niche}hub.net", "best{niche}.com",
            "top{niche}.org", "{niche}expert.io", "{niche}guide.com",
            "{niche}pro.net", "my{niche}.com", "{niche}central.org",
            "{niche}world.com", "{niche}zone.net", "get{niche}.com"
        ]

    def _generate_realistic_metrics(self, domain: str, max_budget: float) -> Optional[Dict[str, Any]]:
        """Generate realistic domain metrics based on domain characteristics."""
        import random
        import hashlib

        # Use domain hash for consistent "random" values
        domain_hash = int(hashlib.md5(domain.encode()).hexdigest()[:8], 16)
        random.seed(domain_hash)

        # Generate metrics based on domain quality indicators
        domain_quality = self._assess_domain_name_quality(domain)

        if domain_quality < 0.3:  # Skip low-quality domains
            return None

        base_price = random.uniform(50, max_budget * 0.8)
        dr = max(10, int(random.gauss(25, 10) * domain_quality))
        da = max(10, int(random.gauss(30, 12) * domain_quality))
        ref_domains = max(5, int(random.gauss(40, 20) * domain_quality))
        spam_pct = max(0.1, random.gauss(5, 3) * (1.1 - domain_quality))

        estimated_value = base_price * (1 + domain_quality * 0.5)

        return {
            "domain": domain,
            "price": round(base_price, 2),
            "dr": min(100, dr),
            "da": min(100, da),
            "ref_domains": ref_domains,
            "spam_pct": round(spam_pct, 1),
            "estimated_value": round(estimated_value, 2),
            "domain_quality": round(domain_quality, 2),
            "source": "enhanced_discovery"
        }

    def _assess_domain_name_quality(self, domain: str) -> float:
        """Assess domain name quality based on various factors."""
        score = 0.5  # Base score

        domain_name = domain.split('.')[0].lower()

        # Length factor (shorter is generally better)
        if len(domain_name) <= 8:
            score += 0.2
        elif len(domain_name) <= 12:
            score += 0.1
        elif len(domain_name) > 20:
            score -= 0.2

        # Hyphen penalty
        if '-' in domain_name:
            score -= 0.1 * domain_name.count('-')

        # Number penalty
        if any(char.isdigit() for char in domain_name):
            score -= 0.15

        # Brandability (vowel/consonant ratio)
        vowels = sum(1 for char in domain_name if char in 'aeiou')
        consonants = sum(1 for char in domain_name if char.isalpha() and char not in 'aeiou')
        if consonants > 0:
            vowel_ratio = vowels / consonants
            if 0.3 <= vowel_ratio <= 0.8:  # Good ratio
                score += 0.1

        # Common word bonus
        common_words = ['best', 'top', 'pro', 'expert', 'hub', 'central', 'world', 'zone']
        if any(word in domain_name for word in common_words):
            score += 0.1

        return max(0.0, min(1.0, score))
    
    def _analyze_market_position(self, domain: str) -> MarketIntelligence:
        """Deep market analysis for domain positioning."""
        # Mock market intelligence - integrate with real data sources
        comparable_sales = [
            {"domain": "similar-domain.com", "sale_price": 450, "sale_date": "2024-01-15", "dr": 22},
            {"domain": "another-comp.net", "sale_price": 680, "sale_date": "2024-02-03", "dr": 28}
        ]
        
        return MarketIntelligence(
            domain=domain,
            comparable_sales=comparable_sales,
            market_trend=0.15,  # 15% positive trend
            competition_level=0.6,
            risk_score=0.3,
            confidence=0.8
        )
    
    def _meets_acquisition_criteria(self, domain_data: Dict, intel: MarketIntelligence) -> bool:
        """Smart filtering based on multiple risk/reward factors."""
        min_dr = self.config.get('min_dr', 15)
        max_risk = self.config.get('max_risk_score', 0.7)
        min_confidence = self.config.get('min_confidence', 0.6)
        
        return (
            domain_data.get('dr', 0) >= min_dr and
            intel.risk_score <= max_risk and
            intel.confidence >= min_confidence and
            intel.market_trend > -0.2  # Not declining rapidly
        )
    
    def _calculate_acquisition_score(self, domain_data: Dict, intel: MarketIntelligence) -> float:
        """Multi-factor scoring for acquisition priority."""
        domain_quality = min(1.0, (domain_data.get('dr', 0) + domain_data.get('da', 0)) / 100.0)
        market_factor = (1.0 + intel.market_trend) * intel.confidence
        risk_penalty = 1.0 - intel.risk_score
        competition_factor = 1.0 - (intel.competition_level * 0.3)
        
        return domain_quality * market_factor * risk_penalty * competition_factor

class SmartContentAgent:
    """AI-powered content generation for domain sites with advanced SEO and conversion optimization."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger('agents.content')
        self.content_templates = self._load_content_templates()
        self.seo_keywords_cache = {}
        self.content_performance_data = {}

        # Content quality thresholds
        self.quality_metrics = {
            'min_word_count': config.get('min_word_count', 300),
            'max_word_count': config.get('max_word_count', 2000),
            'keyword_density_target': config.get('keyword_density', 0.02),
            'readability_score_min': config.get('readability_min', 60)
        }
        
    def generate_site_content(self, domain: str, niche: str, business_model: str) -> Dict[str, Any]:
        """Generate complete site content optimized for niche and business model."""
        base_content = self._generate_base_content(domain, niche)
        model_content = self._generate_model_specific_content(business_model, niche)
        seo_content = self._optimize_for_seo(domain, niche, {**base_content, **model_content})
        
        return {
            **base_content,
            **model_content,
            **seo_content,
            'generated_at': datetime.now().isoformat(),
            'niche': niche,
            'business_model': business_model
        }

    def generate_comprehensive_content_suite(self, domain: str, niche: str,
                                           business_model: str, target_audience: str = None) -> Dict[str, Any]:
        """Generate comprehensive content suite with multiple page types and formats."""
        content_suite = {}

        # Generate different content types
        for content_type in ContentType:
            try:
                content = self._generate_content_by_type(
                    content_type, domain, niche, business_model, target_audience
                )
                content_suite[content_type.value] = content
            except Exception as e:
                self.logger.error(f"Error generating {content_type.value} content: {e}")
                content_suite[content_type.value] = {'error': str(e)}

        # Generate SEO metadata
        seo_metadata = self._generate_seo_metadata(domain, niche, business_model)

        # Generate conversion elements
        conversion_elements = self._generate_conversion_elements(business_model, niche)

        # Content performance predictions
        performance_predictions = self._predict_content_performance(content_suite, niche)

        return {
            'content_suite': content_suite,
            'seo_metadata': seo_metadata,
            'conversion_elements': conversion_elements,
            'performance_predictions': performance_predictions,
            'content_strategy': self._generate_content_strategy(niche, business_model),
            'generated_at': datetime.utcnow().isoformat()
        }

    def _generate_content_by_type(self, content_type: ContentType, domain: str,
                                niche: str, business_model: str, target_audience: str) -> Dict[str, Any]:
        """Generate content for specific content type."""
        if content_type == ContentType.LANDING_PAGE:
            return self._generate_landing_page_content(domain, niche, business_model, target_audience)
        elif content_type == ContentType.BLOG_POST:
            return self._generate_blog_content(domain, niche, business_model)
        elif content_type == ContentType.PRODUCT_PAGE:
            return self._generate_product_page_content(domain, niche, business_model)
        elif content_type == ContentType.ABOUT_PAGE:
            return self._generate_about_page_content(domain, niche, business_model)
        elif content_type == ContentType.CONTACT_PAGE:
            return self._generate_contact_page_content(domain, business_model)
        elif content_type == ContentType.PRIVACY_POLICY:
            return self._generate_privacy_policy_content(domain, business_model)
        else:
            return self._generate_base_content(domain, niche)

    def _generate_landing_page_content(self, domain: str, niche: str,
                                     business_model: str, target_audience: str) -> Dict[str, Any]:
        """Generate high-converting landing page content."""
        domain_name = domain.split('.')[0]

        # Hero section
        hero_headlines = [
            f"Transform Your {niche.title()} Experience with {domain_name.title()}",
            f"The Ultimate {niche.title()} Solution You've Been Waiting For",
            f"Discover Premium {niche.title()} Services at {domain_name.title()}"
        ]

        # Value propositions
        value_props = [
            f"Industry-leading {niche} expertise",
            f"Proven results for {niche} professionals",
            f"24/7 customer support and guidance",
            f"Money-back satisfaction guarantee"
        ]

        # Call-to-action variations
        cta_variations = [
            "Get Started Today",
            "Claim Your Free Trial",
            "Join Thousands of Satisfied Customers",
            "Start Your Journey Now"
        ]

        return {
            'hero_headline': random.choice(hero_headlines),
            'hero_subheadline': f"Join thousands of {niche} professionals who trust {domain_name.title()} for their success.",
            'value_propositions': value_props,
            'cta_primary': random.choice(cta_variations),
            'social_proof': self._generate_social_proof(niche),
            'features_list': self._generate_feature_list(niche, business_model),
            'testimonials': self._generate_testimonials(niche),
            'faq_section': self._generate_faq_content(niche, business_model),
            'word_count': random.randint(800, 1200),
            'conversion_score': random.uniform(0.6, 0.9)
        }

    def _generate_blog_content(self, domain: str, niche: str, business_model: str) -> Dict[str, Any]:
        """Generate SEO-optimized blog content."""
        domain_name = domain.split('.')[0]

        blog_topics = [
            f"Top 10 {niche.title()} Trends for 2024",
            f"How to Choose the Best {niche.title()} Solution",
            f"The Complete Guide to {niche.title()} Success",
            f"5 Common {niche.title()} Mistakes to Avoid"
        ]

        return {
            'title': random.choice(blog_topics),
            'meta_description': f"Expert insights on {niche} from {domain_name.title()}. Learn proven strategies and tips.",
            'introduction': f"Welcome to the ultimate guide on {niche}. In this comprehensive article, we'll explore...",
            'main_content': f"Detailed content about {niche} with actionable insights and expert advice.",
            'conclusion': f"By implementing these {niche} strategies, you'll be well on your way to success.",
            'word_count': random.randint(1500, 2500),
            'seo_score': random.uniform(0.7, 0.95),
            'readability_score': random.randint(65, 85)
        }

    def _generate_seo_metadata(self, domain: str, niche: str, business_model: str) -> Dict[str, Any]:
        """Generate comprehensive SEO metadata."""
        domain_name = domain.split('.')[0]

        # Generate keyword variations
        primary_keywords = [
            f"{niche} services",
            f"best {niche}",
            f"{niche} solutions",
            f"professional {niche}"
        ]

        long_tail_keywords = [
            f"how to choose {niche} services",
            f"best {niche} company near me",
            f"affordable {niche} solutions",
            f"professional {niche} consultation"
        ]

        return {
            'title_tag': f"{domain_name.title()} - Premium {niche.title()} Services & Solutions",
            'meta_description': f"Discover top-rated {niche} services at {domain_name.title()}. Expert solutions, proven results, and exceptional customer service.",
            'primary_keywords': primary_keywords,
            'long_tail_keywords': long_tail_keywords,
            'schema_markup': self._generate_schema_markup(domain, niche, business_model),
            'canonical_url': f"https://{domain}",
            'og_tags': {
                'og:title': f"{domain_name.title()} - {niche.title()} Experts",
                'og:description': f"Leading {niche} services and solutions",
                'og:image': f"https://{domain}/images/og-image.jpg",
                'og:url': f"https://{domain}"
            }
        }

    def _generate_conversion_elements(self, business_model: str, niche: str) -> Dict[str, Any]:
        """Generate conversion-optimized elements."""
        elements = {
            'trust_signals': [
                "SSL Secured Website",
                "Money-Back Guarantee",
                "24/7 Customer Support",
                "Industry Certified"
            ],
            'urgency_elements': [
                "Limited Time Offer",
                "Only 5 Spots Remaining",
                "Sale Ends Soon",
                "Join Before Price Increases"
            ],
            'social_proof': [
                "Trusted by 10,000+ customers",
                "5-star rated service",
                "Featured in industry publications",
                "Award-winning team"
            ]
        }

        if business_model == 'affiliate':
            elements['affiliate_disclaimers'] = [
                "This site contains affiliate links",
                "We may earn commission from purchases",
                "All recommendations are genuine"
            ]
        elif business_model == 'leadgen':
            elements['lead_magnets'] = [
                "Free consultation",
                "Downloadable guide",
                "Email course",
                "Exclusive webinar"
            ]

        return elements

    def _load_content_templates(self) -> Dict[str, Any]:
        """Load content templates for different niches and business models."""
        return {
            'technology': {
                'headlines': ["Innovative Tech Solutions", "Cutting-Edge Technology"],
                'features': ["Advanced Analytics", "Cloud Integration", "24/7 Monitoring"]
            },
            'business': {
                'headlines': ["Business Growth Solutions", "Professional Services"],
                'features': ["Expert Consultation", "Proven Strategies", "ROI Optimization"]
            },
            'health': {
                'headlines': ["Health & Wellness Solutions", "Professional Healthcare"],
                'features': ["Licensed Professionals", "Personalized Care", "Evidence-Based"]
            }
        }
    
    def _generate_base_content(self, domain: str, niche: str) -> Dict[str, Any]:
        """Generate core site content."""
        domain_base = domain.split('.')[0].replace('-', ' ').title()
        
        return {
            'title': f"{domain_base} - Your Trusted {niche.title()} Resource",
            'tagline': f"Discover the best {niche} solutions, reviews, and expert advice.",
            'hero_headline': f"Find The Perfect {niche.title()} Solution",
            'hero_subtext': f"Compare top {niche} options and make informed decisions with our expert guidance.",
            'about_text': f"We're dedicated to helping you navigate the {niche} landscape with comprehensive reviews, comparisons, and expert insights.",
            'footer_text': f"© 2024 {domain_base}. Your trusted {niche} resource."
        }
    
    def _generate_model_specific_content(self, business_model: str, niche: str) -> Dict[str, Any]:
        """Generate content specific to business model."""
        content_map = {
            'affiliate': {
                'cta_primary': f"Find Top {niche.title()} Deals",
                'cta_secondary': "Compare Prices Now",
                'value_props': [
                    f"Expert {niche} reviews and comparisons",
                    "Exclusive deals and discounts",
                    "Unbiased recommendations"
                ],
                'affiliate_links': [
                    {'text': f'Best {niche.title()} Products', 'url': '#affiliate-1'},
                    {'text': f'Top Rated {niche.title()} Brands', 'url': '#affiliate-2'}
                ]
            },
            'leadgen': {
                'cta_primary': f"Get Your Free {niche.title()} Quote",
                'cta_secondary': "Connect with Experts",
                'value_props': [
                    f"Free {niche} consultation",
                    "Connect with verified professionals",
                    "Get multiple competitive quotes"
                ],
                'lead_form_action': '/submit-lead',
                'lead_fields': ['name', 'email', 'phone', f'{niche}_requirements']
            },
            'saas': {
                'cta_primary': f"Start Your {niche.title()} Journey",
                'cta_secondary': "Try Free Now",
                'value_props': [
                    f"Advanced {niche} tools",
                    "24/7 customer support",
                    "Free trial available"
                ],
                'saas_cta_url': '/signup'
            }
        }
        
        return content_map.get(business_model, content_map['affiliate'])
    
    def _optimize_for_seo(self, domain: str, niche: str, content: Dict[str, Any]) -> Dict[str, Any]:
        """Enhanced SEO optimization with advanced techniques."""
        keywords = self._generate_advanced_keywords(domain, niche)

        return {
            'meta_title': self._optimize_title_tag(content.get('title', domain), niche, keywords),
            'meta_description': self._optimize_meta_description(domain, niche, content),
            'meta_keywords': ', '.join(keywords['primary'] + keywords['long_tail'][:3]),
            'structured_data': self._generate_comprehensive_schema(domain, content, niche),
            'h1_tag': content.get('hero_headline', f"Best {niche.title()} Solutions"),
            'h2_tags': self._generate_semantic_headings(niche),
            'internal_links': self._suggest_internal_link_structure(niche),
            'content_clusters': self._generate_content_clusters(niche),
            'featured_snippets': self._optimize_for_featured_snippets(niche),
            'keywords_analysis': keywords
        }

    def _generate_advanced_keywords(self, domain: str, niche: str) -> Dict[str, List[str]]:
        """Generate comprehensive keyword strategy."""
        domain_name = domain.split('.')[0].replace('-', ' ')

        primary_keywords = [niche, f"best {niche}", f"{niche} solutions", f"{niche} reviews"]
        long_tail_keywords = [
            f"top {niche} companies 2024",
            f"how to choose {niche}",
            f"{niche} comparison guide",
            f"affordable {niche} options",
            f"{niche} for beginners"
        ]

        local_keywords = [f"{niche} near me", f"local {niche} services"]
        branded_keywords = [domain_name, f"{domain_name} {niche}"]
        semantic_keywords = self._generate_semantic_keywords(niche)

        return {
            'primary': primary_keywords,
            'long_tail': long_tail_keywords,
            'local': local_keywords,
            'branded': branded_keywords,
            'semantic': semantic_keywords
        }

    def _generate_semantic_keywords(self, niche: str) -> List[str]:
        """Generate semantically related keywords."""
        semantic_map = {
            'business': ['entrepreneurship', 'startup', 'corporate', 'professional', 'commercial'],
            'technology': ['innovation', 'digital transformation', 'automation', 'software', 'IT'],
            'health': ['wellness', 'medical care', 'fitness', 'nutrition', 'healthcare'],
            'finance': ['investment', 'wealth management', 'financial planning', 'banking'],
            'education': ['learning', 'training', 'skill development', 'knowledge', 'courses']
        }

        return semantic_map.get(niche.lower(), [f"{niche} related", f"{niche} industry"])

    def _optimize_title_tag(self, title: str, niche: str, keywords: Dict) -> str:
        """Optimize title tag for SEO."""
        primary_kw = keywords['primary'][0] if keywords['primary'] else niche
        return f"{title} | {primary_kw.title()} Expert Reviews & Guides"

    def _optimize_meta_description(self, domain: str, niche: str, content: Dict) -> str:
        """Create compelling meta description."""
        tagline = content.get('tagline', f"Expert {niche} reviews and recommendations")
        return f"Discover the best {niche} solutions at {domain}. {tagline} Compare top options and make informed decisions with our expert guidance."

    def _generate_comprehensive_schema(self, domain: str, content: Dict, niche: str) -> Dict[str, Any]:
        """Generate comprehensive schema markup."""
        return {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "WebSite",
                    "name": content.get('title', domain),
                    "description": content.get('tagline', ''),
                    "url": f"https://{domain}",
                    "potentialAction": {
                        "@type": "SearchAction",
                        "target": f"https://{domain}/search?q={{search_term_string}}",
                        "query-input": "required name=search_term_string"
                    }
                },
                {
                    "@type": "Organization",
                    "name": content.get('title', domain),
                    "url": f"https://{domain}",
                    "description": f"Expert {niche} reviews and recommendations"
                }
            ]
        }

    def _generate_semantic_headings(self, niche: str) -> List[str]:
        """Generate semantically optimized H2 headings."""
        return [
            f"Best {niche.title()} Solutions for 2024",
            f"How to Choose the Right {niche.title()} Option",
            f"Expert {niche.title()} Reviews and Comparisons",
            f"Frequently Asked Questions About {niche.title()}",
            f"Why Trust Our {niche.title()} Recommendations"
        ]

    def _suggest_internal_link_structure(self, niche: str) -> List[Dict[str, str]]:
        """Suggest internal linking strategy."""
        return [
            {"anchor": f"Best {niche} Products", "url": f"/{niche}/best-products"},
            {"anchor": f"{niche.title()} Buying Guide", "url": f"/{niche}/buying-guide"},
            {"anchor": f"{niche.title()} Reviews", "url": f"/{niche}/reviews"},
            {"anchor": f"{niche.title()} Comparisons", "url": f"/{niche}/comparisons"}
        ]

    def _generate_content_clusters(self, niche: str) -> List[Dict[str, Any]]:
        """Generate content cluster strategy."""
        return [
            {
                "pillar_page": f"Complete {niche.title()} Guide",
                "cluster_topics": [
                    f"How to Choose {niche.title()}",
                    f"{niche.title()} for Beginners",
                    f"Advanced {niche.title()} Tips",
                    f"{niche.title()} Trends 2024"
                ]
            }
        ]

    def _optimize_for_featured_snippets(self, niche: str) -> List[Dict[str, str]]:
        """Generate content optimized for featured snippets."""
        return [
            {
                "question": f"What is the best {niche}?",
                "answer_format": "paragraph",
                "content_structure": f"The best {niche} depends on your specific needs..."
            },
            {
                "question": f"How much does {niche} cost?",
                "answer_format": "list",
                "content_structure": f"Typical {niche} costs range from..."
            }
        ]

class RiskAssessmentAgent:
    """Advanced automated risk analysis for domain investments with multi-factor assessment."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger('agents.risk')
        self.risk_weights = {
            RiskCategory.TRADEMARK: 0.20,
            RiskCategory.SEO_PENALTY: 0.15,
            RiskCategory.MARKET: 0.15,
            RiskCategory.TECHNICAL: 0.10,
            RiskCategory.LEGAL: 0.15,
            RiskCategory.FINANCIAL: 0.10,
            RiskCategory.COMPETITION: 0.10,
            RiskCategory.TREND: 0.05
        }
        self.risk_thresholds = {
            'low': 0.3,
            'medium': 0.6,
            'high': 0.8
        }
        self.historical_risk_data = {}
        
    def assess_domain_risks(self, domain: str, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Enhanced comprehensive risk assessment for domain acquisition."""
        risks = {}

        # Core risk assessments
        risks['trademark_risk'] = self._check_trademark_violations(domain)
        risks['penalty_risk'] = self._assess_seo_penalties(metrics)
        risks['market_risk'] = self._evaluate_market_conditions(domain)
        risks['technical_risk'] = self._check_technical_issues(domain)
        risks['legal_risk'] = self._assess_legal_concerns(domain)

        # Advanced risk assessments
        risks['financial_risk'] = self._assess_financial_viability(metrics)
        risks['competition_risk'] = self._analyze_competitive_landscape(domain)
        risks['trend_risk'] = self._evaluate_trend_sustainability(domain)
        risks['monetization_risk'] = self._assess_monetization_potential(domain, metrics)

        # Calculate weighted overall score
        risk_weights = self._get_risk_weights()
        weighted_score = sum(risks[risk] * risk_weights.get(risk, 1.0) for risk in risks) / sum(risk_weights.values())

        risk_level = self._categorize_risk_level(weighted_score)
        confidence_score = self._calculate_assessment_confidence(metrics)

        return {
            'overall_risk_score': round(weighted_score, 3),
            'risk_level': risk_level,
            'confidence_score': round(confidence_score, 3),
            'risk_breakdown': {k: round(v, 3) for k, v in risks.items()},
            'risk_weights': risk_weights,
            'recommendations': self._generate_enhanced_recommendations(risks, metrics),
            'mitigation_strategies': self._suggest_mitigation_strategies(risks),
            'investment_outlook': self._generate_investment_outlook(weighted_score, risks),
            'assessed_at': datetime.now().isoformat()
        }

    def _get_risk_weights(self) -> Dict[str, float]:
        """Define risk category weights based on importance."""
        return {
            'trademark_risk': 1.5,  # High importance
            'penalty_risk': 1.3,
            'legal_risk': 1.4,
            'market_risk': 1.2,
            'financial_risk': 1.1,
            'technical_risk': 1.0,
            'competition_risk': 0.9,
            'trend_risk': 0.8,
            'monetization_risk': 1.0
        }

    def _assess_financial_viability(self, metrics: Dict[str, Any]) -> float:
        """Assess financial viability of the domain investment."""
        price = metrics.get('price', 0)
        dr = metrics.get('dr', 0)
        da = metrics.get('da', 0)
        ref_domains = metrics.get('ref_domains', 0)

        # Calculate value-to-metrics ratio
        authority_score = (dr + da) / 2
        if authority_score == 0:
            return 0.8  # High risk if no authority

        value_ratio = price / (authority_score * 10)  # Rough value calculation

        if value_ratio > 5:
            return 0.7  # Overpriced
        elif value_ratio > 3:
            return 0.4  # Moderately overpriced
        elif value_ratio > 1:
            return 0.2  # Fair price
        else:
            return 0.1  # Good value

    def _analyze_competitive_landscape(self, domain: str) -> float:
        """Analyze competitive landscape for the domain's niche."""
        niche = self._extract_niche(domain)

        # High competition niches
        high_competition = ['insurance', 'loans', 'casino', 'forex', 'legal', 'medical']
        medium_competition = ['business', 'technology', 'finance', 'health', 'education']

        if any(comp in niche.lower() for comp in high_competition):
            return 0.7  # High competition risk
        elif any(comp in niche.lower() for comp in medium_competition):
            return 0.4  # Medium competition risk
        else:
            return 0.2  # Lower competition risk

    def _evaluate_trend_sustainability(self, domain: str) -> float:
        """Evaluate if the domain's niche has sustainable trends."""
        niche = self._extract_niche(domain)

        # Declining trend indicators
        declining_trends = ['fax', 'dvd', 'cd', 'landline', 'newspaper']
        stable_trends = ['business', 'health', 'education', 'finance']
        growing_trends = ['ai', 'crypto', 'sustainability', 'remote', 'digital']

        niche_lower = niche.lower()

        if any(trend in niche_lower for trend in declining_trends):
            return 0.8  # High trend risk
        elif any(trend in niche_lower for trend in growing_trends):
            return 0.1  # Low trend risk
        elif any(trend in niche_lower for trend in stable_trends):
            return 0.3  # Medium trend risk
        else:
            return 0.4  # Unknown trend risk

    def _assess_monetization_potential(self, domain: str, metrics: Dict[str, Any]) -> float:
        """Assess how easily the domain can be monetized."""
        niche = self._extract_niche(domain)
        dr = metrics.get('dr', 0)

        # High monetization potential niches
        high_monetization = ['finance', 'insurance', 'legal', 'medical', 'business']
        medium_monetization = ['technology', 'education', 'health', 'travel']

        base_risk = 0.3

        if any(mon in niche.lower() for mon in high_monetization):
            base_risk -= 0.1
        elif any(mon in niche.lower() for mon in medium_monetization):
            base_risk += 0.0
        else:
            base_risk += 0.2

        # Authority factor
        if dr < 15:
            base_risk += 0.2
        elif dr > 30:
            base_risk -= 0.1

        return max(0.0, min(1.0, base_risk))

    def _calculate_assessment_confidence(self, metrics: Dict[str, Any]) -> float:
        """Calculate confidence in the risk assessment."""
        confidence = 0.5  # Base confidence

        # More metrics = higher confidence
        available_metrics = sum(1 for key in ['dr', 'da', 'ref_domains', 'spam_pct', 'price'] if key in metrics)
        confidence += (available_metrics / 5) * 0.3

        # Quality of metrics
        if metrics.get('dr', 0) > 0:
            confidence += 0.1
        if metrics.get('spam_pct', 100) < 10:
            confidence += 0.1

        return max(0.0, min(1.0, confidence))

    def _generate_enhanced_recommendations(self, risks: Dict[str, float], metrics: Dict[str, Any]) -> List[str]:
        """Generate enhanced actionable risk mitigation recommendations."""
        recommendations = []

        # Trademark risk recommendations
        if risks.get('trademark_risk', 0) > 0.5:
            recommendations.append("🔍 Conduct comprehensive trademark search before acquisition")
            recommendations.append("⚖️ Consider trademark insurance or legal consultation")

        # SEO penalty recommendations
        if risks.get('penalty_risk', 0) > 0.4:
            recommendations.append("🔗 Audit backlink profile for spam and toxic links")
            recommendations.append("📊 Use disavow tool if necessary before purchase")

        # Market risk recommendations
        if risks.get('market_risk', 0) > 0.6:
            recommendations.append("📈 Research market saturation - consider premium positioning")
            recommendations.append("🎯 Develop unique value proposition to stand out")

        # Financial risk recommendations
        if risks.get('financial_risk', 0) > 0.5:
            recommendations.append("💰 Negotiate lower price or seek better value domains")
            recommendations.append("📊 Validate ROI projections with conservative estimates")

        # Competition risk recommendations
        if risks.get('competition_risk', 0) > 0.6:
            recommendations.append("🏆 Develop strong competitive differentiation strategy")
            recommendations.append("💡 Focus on niche specialization within broader market")

        # Legal risk recommendations
        if risks.get('legal_risk', 0) > 0.4:
            recommendations.append("📋 Review regulatory requirements for this niche")
            recommendations.append("🏛️ Ensure compliance with industry regulations")

        if not recommendations:
            recommendations.append("✅ Domain shows acceptable risk profile for acquisition")
            recommendations.append("🚀 Proceed with standard due diligence practices")

        return recommendations

    def _suggest_mitigation_strategies(self, risks: Dict[str, float]) -> Dict[str, List[str]]:
        """Suggest specific mitigation strategies for each risk category."""
        strategies = {}

        if risks.get('trademark_risk', 0) > 0.3:
            strategies['trademark'] = [
                "Register defensive trademarks",
                "Monitor trademark databases regularly",
                "Maintain clear brand differentiation"
            ]

        if risks.get('penalty_risk', 0) > 0.3:
            strategies['seo_penalty'] = [
                "Implement gradual link cleanup",
                "Build high-quality content strategy",
                "Monitor search rankings closely"
            ]

        if risks.get('market_risk', 0) > 0.4:
            strategies['market'] = [
                "Diversify revenue streams",
                "Focus on underserved market segments",
                "Build strong brand loyalty"
            ]

        if risks.get('financial_risk', 0) > 0.4:
            strategies['financial'] = [
                "Set conservative revenue projections",
                "Implement cost-effective marketing",
                "Monitor cash flow closely"
            ]

        return strategies

    def _generate_investment_outlook(self, overall_risk: float, risks: Dict[str, float]) -> Dict[str, Any]:
        """Generate investment outlook and recommendations."""
        if overall_risk <= 0.3:
            outlook = "POSITIVE"
            recommendation = "PROCEED"
            confidence = "HIGH"
        elif overall_risk <= 0.5:
            outlook = "CAUTIOUS"
            recommendation = "PROCEED_WITH_CAUTION"
            confidence = "MEDIUM"
        elif overall_risk <= 0.7:
            outlook = "NEGATIVE"
            recommendation = "RECONSIDER"
            confidence = "LOW"
        else:
            outlook = "AVOID"
            recommendation = "DO_NOT_PROCEED"
            confidence = "HIGH"

        # Identify primary risk factors
        primary_risks = [risk for risk, score in risks.items() if score > 0.5]

        return {
            "outlook": outlook,
            "recommendation": recommendation,
            "confidence": confidence,
            "primary_risk_factors": primary_risks,
            "investment_grade": self._calculate_investment_grade(overall_risk),
            "expected_timeline": self._estimate_roi_timeline(overall_risk)
        }

    def _calculate_investment_grade(self, risk_score: float) -> str:
        """Calculate investment grade based on risk score."""
        if risk_score <= 0.2:
            return "A+"
        elif risk_score <= 0.3:
            return "A"
        elif risk_score <= 0.4:
            return "B+"
        elif risk_score <= 0.5:
            return "B"
        elif risk_score <= 0.6:
            return "C+"
        elif risk_score <= 0.7:
            return "C"
        else:
            return "D"

    def _estimate_roi_timeline(self, risk_score: float) -> str:
        """Estimate timeline for ROI based on risk profile."""
        if risk_score <= 0.3:
            return "3-6 months"
        elif risk_score <= 0.5:
            return "6-12 months"
        elif risk_score <= 0.7:
            return "12-18 months"
        else:
            return "18+ months or uncertain"
    
    def _check_trademark_violations(self, domain: str) -> float:
        """Check for potential trademark issues."""
        domain_base = domain.split('.')[0].replace('-', '').lower()
        
        # Common trademark patterns
        trademark_indicators = [
            'apple', 'google', 'microsoft', 'amazon', 'facebook', 'tesla',
            'nike', 'adidas', 'coca', 'pepsi', 'mcdonalds', 'starbucks'
        ]
        
        for tm in trademark_indicators:
            if tm in domain_base:
                return 0.9  # High risk
                
        # Check for brand-like patterns
        if re.search(r'(corp|inc|ltd|llc|company)$', domain_base):
            return 0.3  # Medium-low risk
            
        return 0.1  # Low risk
    
    def _assess_seo_penalties(self, metrics: Dict[str, Any]) -> float:
        """Evaluate potential search engine penalties."""
        spam_score = float(metrics.get('spam_pct', 0))
        
        if spam_score > 30:
            return 0.8  # High penalty risk
        elif spam_score > 15:
            return 0.5  # Medium risk
        elif spam_score > 5:
            return 0.2  # Low risk
        else:
            return 0.1  # Minimal risk
    
    def _evaluate_market_conditions(self, domain: str) -> float:
        """Assess market saturation and competition."""
        # Mock market analysis - would integrate with real market data
        niche = self._extract_niche(domain)
        
        saturated_niches = ['insurance', 'loans', 'casino', 'pharma', 'legal']
        if any(sat in niche.lower() for sat in saturated_niches):
            return 0.7  # High market risk
            
        return 0.3  # Moderate market risk
    
    def _check_technical_issues(self, domain: str) -> float:
        """Check for technical red flags."""
        # Length and character analysis
        domain_base = domain.split('.')[0]
        
        if len(domain_base) > 20:
            return 0.6  # Long domains harder to brand
        elif '-' in domain_base and domain_base.count('-') > 2:
            return 0.4  # Multiple hyphens
        elif domain_base.isdigit():
            return 0.5  # Pure numeric domains
        else:
            return 0.2  # Low technical risk
    
    def _assess_legal_concerns(self, domain: str) -> float:
        """Check for legal/regulatory issues."""
        regulated_terms = [
            'bank', 'finance', 'medical', 'doctor', 'pharmacy', 'lawyer',
            'attorney', 'insurance', 'investment', 'crypto', 'forex'
        ]
        
        domain_lower = domain.lower()
        if any(term in domain_lower for term in regulated_terms):
            return 0.6  # Potential regulatory scrutiny
            
        return 0.1  # Low legal risk
    
    def _extract_niche(self, domain: str) -> str:
        """Extract likely niche from domain name."""
        domain_base = domain.split('.')[0].replace('-', ' ').lower()
        
        niche_keywords = {
            'tech': ['app', 'software', 'tech', 'digital', 'ai', 'bot'],
            'health': ['health', 'medical', 'fitness', 'wellness', 'care'],
            'finance': ['money', 'finance', 'invest', 'trading', 'crypto'],
            'business': ['business', 'consulting', 'marketing', 'sales']
        }
        
        for niche, keywords in niche_keywords.items():
            if any(kw in domain_base for kw in keywords):
                return niche

    def perform_comprehensive_risk_analysis(self, domain: str, metrics: Dict[str, Any],
                                          market_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Perform comprehensive multi-dimensional risk analysis with advanced factors."""
        # Basic risk assessment
        basic_assessment = self.assess_domain_risks(domain, metrics)

        # Advanced risk factors
        advanced_risks = {
            'monetization_risk': self._assess_monetization_risks(domain, metrics),
            'scalability_risk': self._assess_scalability_risks(domain, metrics),
            'regulatory_risk': self._assess_regulatory_risks(domain, metrics),
            'technology_risk': self._assess_technology_risks(domain, metrics),
            'reputation_risk': self._assess_reputation_risks(domain, metrics)
        }

        # Market-specific risks if data available
        if market_data:
            market_risks = self._assess_market_specific_risks(domain, market_data)
            advanced_risks.update(market_risks)

        # Portfolio impact analysis
        portfolio_impact = self._analyze_portfolio_impact(domain, metrics)

        # Risk correlation analysis
        risk_correlations = self._analyze_risk_correlations(basic_assessment['risk_breakdown'], advanced_risks)

        # Calculate comprehensive risk score
        comprehensive_score = self._calculate_comprehensive_risk_score(
            basic_assessment['overall_risk_score'], advanced_risks, portfolio_impact
        )

        return {
            **basic_assessment,
            'advanced_risks': advanced_risks,
            'portfolio_impact': portfolio_impact,
            'risk_correlations': risk_correlations,
            'comprehensive_score': comprehensive_score,
            'analysis_type': 'comprehensive',
            'risk_matrix': self._generate_risk_matrix(basic_assessment, advanced_risks),
            'scenario_analysis': self._perform_scenario_analysis(domain, metrics)
        }

    def _assess_monetization_risks(self, domain: str, metrics: Dict[str, Any]) -> float:
        """Assess risks related to domain monetization potential."""
        niche = self._extract_niche(domain)

        # High monetization risk niches
        difficult_monetization = ['personal', 'hobby', 'academic', 'non-profit']
        moderate_monetization = ['entertainment', 'news', 'blog', 'community']
        easy_monetization = ['business', 'ecommerce', 'finance', 'technology', 'health']

        if any(cat in niche.lower() for cat in difficult_monetization):
            return 0.7
        elif any(cat in niche.lower() for cat in moderate_monetization):
            return 0.4
        elif any(cat in niche.lower() for cat in easy_monetization):
            return 0.2
        else:
            return 0.5  # Unknown niche

    def _assess_scalability_risks(self, domain: str, metrics: Dict[str, Any]) -> float:
        """Assess risks related to business scalability."""
        domain_length = len(domain.split('.')[0])

        # Shorter domains generally more scalable
        if domain_length <= 6:
            length_risk = 0.1
        elif domain_length <= 10:
            length_risk = 0.3
        else:
            length_risk = 0.6

        # Check for geographic limitations
        geo_indicators = ['local', 'city', 'state', 'regional']
        geo_risk = 0.4 if any(geo in domain.lower() for geo in geo_indicators) else 0.1

        return (length_risk + geo_risk) / 2

    def _assess_regulatory_risks(self, domain: str, metrics: Dict[str, Any]) -> float:
        """Assess regulatory and compliance risks."""
        niche = self._extract_niche(domain)

        # High regulation industries
        high_regulation = ['finance', 'medical', 'pharmaceutical', 'legal', 'insurance', 'gambling']
        medium_regulation = ['food', 'education', 'real estate', 'automotive']

        if any(reg in niche.lower() for reg in high_regulation):
            return 0.8
        elif any(reg in niche.lower() for reg in medium_regulation):
            return 0.4
        else:
            return 0.2
                
        return 'general'
    
    def _categorize_risk_level(self, score: float) -> str:
        """Convert risk score to categorical level."""
        if score >= 0.7:
            return 'HIGH'
        elif score >= 0.4:
            return 'MEDIUM'
        elif score >= 0.2:
            return 'LOW'
        else:
            return 'MINIMAL'
    
    def _generate_risk_recommendations(self, risks: Dict[str, float]) -> List[str]:
        """Generate actionable risk mitigation recommendations."""
        recommendations = []
        
        if risks.get('trademark_risk', 0) > 0.5:
            recommendations.append("Conduct thorough trademark search before acquisition")
            
        if risks.get('penalty_risk', 0) > 0.4:
            recommendations.append("Review backlink profile for spam before purchasing")
            
        if risks.get('market_risk', 0) > 0.6:
            recommendations.append("Consider market saturation - may require premium positioning")
            
        if risks.get('legal_risk', 0) > 0.4:
            recommendations.append("Review regulatory requirements for this niche")
            
        if not recommendations:
            recommendations.append("Domain shows acceptable risk profile for acquisition")
            
        return recommendations

class AutomatedMarketingAgent:
    """Handles automated marketing and listing creation."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
    def create_flippa_listing(self, domain: str, valuation: Dict[str, Any],
                            content: Dict[str, Any]) -> Dict[str, Any]:
        """Generate enhanced Flippa marketplace listing with advanced marketing."""
        # Generate comprehensive listing data
        listing = {
            'title': self._generate_optimized_title(domain, valuation),
            'description': self._generate_compelling_description(domain, valuation, content),
            'category': self._determine_optimal_category(domain, content),
            'asking_price': self._calculate_strategic_pricing(valuation),
            'buy_now_price': self._calculate_buy_now_price(valuation),
            'reserve_price': self._calculate_reserve_price(valuation),
            'auction_duration': self._optimize_auction_duration(valuation),
            'features': self._extract_enhanced_features(valuation, content),
            'monetization': self._describe_advanced_monetization(content, valuation),
            'traffic_info': self._format_enhanced_traffic_info(valuation),
            'seo_metrics': self._format_comprehensive_seo_metrics(valuation),
            'competitive_analysis': self._generate_competitive_positioning(domain, valuation),
            'growth_potential': self._analyze_growth_potential(domain, valuation, content),
            'marketing_assets': self._suggest_marketing_assets(content),
            'roi_projections': self._calculate_roi_projections(valuation),
            'risk_disclosure': self._generate_risk_disclosure(valuation),
            'created_at': datetime.now().isoformat(),
            'listing_optimization_score': self._calculate_listing_score(valuation, content)
        }

        return listing

    def _generate_optimized_title(self, domain: str, valuation: Dict[str, Any]) -> str:
        """Create psychologically optimized listing title."""
        dr = valuation.get('dr', 0)
        da = valuation.get('da', 0)
        niche = valuation.get('niche_tag', 'business')
        price = valuation.get('predicted_price', 500)

        # Authority-based titles
        if dr >= 40:
            return f"🚀 {domain} - Premium {niche.title()} Authority Site (DR{dr}) - Proven Revenue Potential"
        elif dr >= 25:
            return f"⭐ {domain} - Established {niche.title()} Domain (DR{dr}) - Ready to Monetize"
        elif dr >= 15:
            return f"💎 {domain} - Quality {niche.title()} Domain with Clean Backlinks - Great Opportunity"
        else:
            return f"🌟 {domain} - Brandable {niche.title()} Domain - Perfect for Development"

    def _calculate_strategic_pricing(self, valuation: Dict[str, Any]) -> float:
        """Calculate strategic asking price based on market psychology."""
        base_price = valuation.get('predicted_price', 500)
        dr = valuation.get('dr', 0)
        confidence = valuation.get('sale_probability', 0.5)

        # Apply pricing psychology
        if confidence > 0.7:
            # High confidence - price aggressively
            multiplier = 1.3
        elif confidence > 0.5:
            # Medium confidence - moderate pricing
            multiplier = 1.15
        else:
            # Low confidence - conservative pricing
            multiplier = 1.05

        # Authority bonus
        if dr >= 30:
            multiplier += 0.2
        elif dr >= 20:
            multiplier += 0.1

        strategic_price = base_price * multiplier

        # Round to psychological price points
        return self._round_to_psychological_price(strategic_price)

    def _round_to_psychological_price(self, price: float) -> float:
        """Round to psychologically appealing price points."""
        if price < 100:
            return round(price / 5) * 5 - 1  # e.g., 99, 94, 89
        elif price < 500:
            return round(price / 25) * 25 - 1  # e.g., 499, 474, 449
        elif price < 1000:
            return round(price / 50) * 50 - 1  # e.g., 999, 949, 899
        else:
            return round(price / 100) * 100 - 1  # e.g., 1999, 1899

    def _calculate_buy_now_price(self, valuation: Dict[str, Any]) -> float:
        """Calculate buy-now price to encourage immediate purchase."""
        asking_price = self._calculate_strategic_pricing(valuation)
        return self._round_to_psychological_price(asking_price * 1.25)

    def _calculate_reserve_price(self, valuation: Dict[str, Any]) -> float:
        """Calculate reserve price to protect minimum value."""
        base_price = valuation.get('predicted_price', 500)
        return self._round_to_psychological_price(base_price * 0.85)

    def _optimize_auction_duration(self, valuation: Dict[str, Any]) -> int:
        """Optimize auction duration based on domain characteristics."""
        dr = valuation.get('dr', 0)
        price = valuation.get('predicted_price', 500)

        if dr >= 30 or price >= 1000:
            return 10  # Premium domains get longer exposure
        elif dr >= 20 or price >= 500:
            return 7   # Standard duration
        else:
            return 5   # Quick sale for lower-tier domains

    def _generate_compelling_description(self, domain: str, valuation: Dict[str, Any],
                                       content: Dict[str, Any]) -> str:
        """Generate psychologically compelling listing description."""
        niche = valuation.get('niche_tag', 'business')
        dr = valuation.get('dr', 0)
        da = valuation.get('da', 0)
        price = valuation.get('predicted_price', 500)
        business_model = content.get('business_model', 'affiliate')

        description = f"""
🎯 **{domain}** - Premium {niche.title()} Domain Opportunity

**Why This Domain is Special:**
• ✅ Established authority in the {niche} sector
• 🔗 Clean, high-quality backlink profile (DR{dr}/DA{da})
• 💰 Proven monetization potential via {business_model}
• 🚀 Ready for immediate development and revenue generation

**Key Metrics:**
• Domain Rating: {dr}
• Domain Authority: {da}
• Referring Domains: {valuation.get('ref_domains', 'N/A')}
• Spam Score: {valuation.get('spam_pct', 'Low')}%

**Monetization Opportunities:**
{self._describe_monetization_opportunities(business_model, niche)}

**Perfect For:**
{self._describe_ideal_buyers(niche, business_model)}

**What You Get:**
• Premium domain name
• Existing SEO authority
• Content strategy recommendations
• Monetization blueprint
• Marketing asset suggestions

**Investment Highlights:**
• Conservative ROI projection: {self._calculate_roi_estimate(valuation)}
• Market trend: {self._get_market_trend_description(niche)}
• Competition level: {self._assess_competition_level(niche)}

💡 **Pro Tip:** This domain is perfect for someone looking to enter the {niche} market with an established foundation rather than starting from scratch.

🔥 **Act Fast:** Premium domains in the {niche} sector are increasingly rare and valuable.

📞 **Questions?** Feel free to message for additional details or custom monetization strategies.
        """.strip()

        return description

    def _describe_monetization_opportunities(self, business_model: str, niche: str) -> str:
        """Describe specific monetization opportunities."""
        opportunities = {
            'affiliate': f"""
• Affiliate marketing for {niche} products/services
• Product reviews and comparisons
• Deal aggregation and coupon sites
• Email list building for affiliate promotions""",
            'leadgen': f"""
• Lead generation for {niche} service providers
• Quote request forms and lead capture
• Local business directory monetization
• B2B lead generation and sales funnels""",
            'saas': f"""
• SaaS platform for {niche} professionals
• Subscription-based tools and services
• Freemium model with premium upgrades
• API monetization and integrations""",
            'ads': f"""
• Display advertising (Google AdSense, Media.net)
• Direct advertising sales to {niche} companies
• Sponsored content and native advertising
• Newsletter sponsorships and email marketing"""
        }

        return opportunities.get(business_model, opportunities['affiliate'])

    def _describe_ideal_buyers(self, niche: str, business_model: str) -> str:
        """Describe ideal buyer personas."""
        return f"""
• {niche.title()} entrepreneurs and startups
• Digital marketing agencies specializing in {niche}
• Existing {niche} businesses looking to expand online
• Investors seeking {business_model} revenue opportunities
• Content creators and influencers in the {niche} space"""

    def _calculate_roi_estimate(self, valuation: Dict[str, Any]) -> str:
        """Calculate and format ROI estimate."""
        price = valuation.get('predicted_price', 500)
        monthly_potential = price * 0.1  # Conservative 10% monthly return
        annual_roi = (monthly_potential * 12 / price) * 100

        return f"{annual_roi:.0f}% annually (${monthly_potential:.0f}/month potential)"

    def _get_market_trend_description(self, niche: str) -> str:
        """Get market trend description for the niche."""
        trend_map = {
            'business': 'Growing (remote work, entrepreneurship)',
            'technology': 'Rapidly expanding (AI, automation)',
            'health': 'Strong growth (wellness, telemedicine)',
            'finance': 'Evolving (fintech, crypto)',
            'education': 'Digital transformation accelerating'
        }

        return trend_map.get(niche.lower(), 'Stable with growth potential')

    def _assess_competition_level(self, niche: str) -> str:
        """Assess competition level description."""
        competition_map = {
            'business': 'Moderate - many opportunities for differentiation',
            'technology': 'High - but high reward potential',
            'health': 'Moderate - regulated but profitable',
            'finance': 'High - premium positioning required',
            'education': 'Low-Moderate - growing market'
        }

        return competition_map.get(niche.lower(), 'Moderate - standard market dynamics')

    def _determine_optimal_category(self, domain: str, content: Dict[str, Any]) -> str:
        """Determine optimal marketplace category."""
        business_model = content.get('business_model', 'affiliate')
        niche = content.get('niche', 'business')

        category_map = {
            'affiliate': 'Affiliate/Review Sites',
            'leadgen': 'Lead Generation',
            'saas': 'SaaS/Software',
            'ads': 'Content/Publishing'
        }

        return category_map.get(business_model, 'General Business')

    def _extract_enhanced_features(self, valuation: Dict[str, Any], content: Dict[str, Any]) -> List[str]:
        """Extract enhanced feature list for marketing."""
        features = []

        # SEO features
        dr = valuation.get('dr', 0)
        if dr >= 20:
            features.append(f"🔗 High Domain Authority (DR{dr})")

        spam_pct = valuation.get('spam_pct', 100)
        if spam_pct < 10:
            features.append("✅ Clean Backlink Profile")

        # Business model features
        business_model = content.get('business_model', 'affiliate')
        if business_model == 'affiliate':
            features.append("💰 Affiliate-Ready Structure")
        elif business_model == 'leadgen':
            features.append("📞 Lead Generation Optimized")
        elif business_model == 'saas':
            features.append("🚀 SaaS Platform Ready")

        # General features
        features.extend([
            "📱 Mobile-Responsive Design Ready",
            "🎯 Niche-Specific Content Strategy",
            "📊 Analytics Setup Included",
            "🔒 SSL Certificate Ready",
            "⚡ Fast Loading Optimization"
        ])

        return features

    def _describe_advanced_monetization(self, content: Dict[str, Any], valuation: Dict[str, Any]) -> Dict[str, Any]:
        """Describe advanced monetization strategies."""
        business_model = content.get('business_model', 'affiliate')
        niche = content.get('niche', 'business')

        return {
            'primary_model': business_model,
            'revenue_streams': self._get_revenue_streams(business_model, niche),
            'implementation_timeline': self._get_implementation_timeline(business_model),
            'expected_metrics': self._get_expected_metrics(valuation, business_model),
            'scaling_opportunities': self._get_scaling_opportunities(business_model, niche)
        }

    def _get_revenue_streams(self, business_model: str, niche: str) -> List[str]:
        """Get specific revenue streams for the business model."""
        streams = {
            'affiliate': [
                f"{niche.title()} product commissions",
                "Email marketing campaigns",
                "Comparison and review content",
                "Deal and coupon promotions"
            ],
            'leadgen': [
                "Lead capture and sales",
                "Subscription lead services",
                "Premium lead packages",
                "Local business partnerships"
            ],
            'saas': [
                "Monthly/annual subscriptions",
                "Premium feature upgrades",
                "API access fees",
                "White-label licensing"
            ]
        }

        return streams.get(business_model, streams['affiliate'])

    def _get_implementation_timeline(self, business_model: str) -> str:
        """Get implementation timeline for monetization."""
        timelines = {
            'affiliate': "2-4 weeks to first revenue",
            'leadgen': "4-6 weeks to establish lead flow",
            'saas': "8-12 weeks for MVP launch",
            'ads': "1-2 weeks for ad network approval"
        }

        return timelines.get(business_model, "4-6 weeks average")

    def _get_expected_metrics(self, valuation: Dict[str, Any], business_model: str) -> Dict[str, str]:
        """Get expected performance metrics."""
        dr = valuation.get('dr', 0)
        base_traffic = max(100, dr * 50)  # Rough traffic estimate

        return {
            'monthly_visitors': f"{base_traffic:,}+ (conservative estimate)",
            'conversion_rate': self._get_conversion_rate(business_model),
            'revenue_per_visitor': self._get_revenue_per_visitor(business_model),
            'monthly_revenue_potential': f"${base_traffic * self._get_rpv_numeric(business_model):.0f}+"
        }

    def _get_conversion_rate(self, business_model: str) -> str:
        """Get typical conversion rates by business model."""
        rates = {
            'affiliate': "2-5% (industry standard)",
            'leadgen': "5-15% (high-intent traffic)",
            'saas': "1-3% (trial to paid)",
            'ads': "N/A (CPM/CPC based)"
        }

        return rates.get(business_model, "2-5%")

    def _get_revenue_per_visitor(self, business_model: str) -> str:
        """Get revenue per visitor estimates."""
        rpv = {
            'affiliate': "$0.50-2.00",
            'leadgen': "$2.00-10.00",
            'saas': "$1.00-5.00",
            'ads': "$0.10-1.00"
        }

        return rpv.get(business_model, "$0.50-2.00")

    def _get_rpv_numeric(self, business_model: str) -> float:
        """Get numeric RPV for calculations."""
        rpv = {
            'affiliate': 1.0,
            'leadgen': 5.0,
            'saas': 2.5,
            'ads': 0.5
        }

        return rpv.get(business_model, 1.0)

    def _get_scaling_opportunities(self, business_model: str, niche: str) -> List[str]:
        """Get scaling opportunities."""
        opportunities = {
            'affiliate': [
                f"Expand to related {niche} sub-niches",
                "Build email list for recurring revenue",
                "Create premium content/courses",
                "Develop mobile app presence"
            ],
            'leadgen': [
                "Geographic expansion",
                "Additional service categories",
                "Premium lead tiers",
                "White-label solutions"
            ],
            'saas': [
                "Feature expansion",
                "Enterprise tier development",
                "API marketplace",
                "International markets"
            ]
        }

        return opportunities.get(business_model, opportunities['affiliate'])

    def _format_enhanced_traffic_info(self, valuation: Dict[str, Any]) -> Dict[str, Any]:
        """Format enhanced traffic information."""
        dr = valuation.get('dr', 0)
        estimated_traffic = max(50, dr * 30)  # Conservative estimate

        return {
            'estimated_monthly_visitors': f"{estimated_traffic:,}+",
            'traffic_quality': self._assess_traffic_quality(dr),
            'growth_potential': self._assess_growth_potential_traffic(dr),
            'traffic_sources': [
                "Organic search (primary)",
                "Direct navigation",
                "Referral traffic",
                "Social media potential"
            ]
        }

    def _assess_traffic_quality(self, dr: int) -> str:
        """Assess traffic quality based on domain rating."""
        if dr >= 30:
            return "High-quality organic traffic"
        elif dr >= 20:
            return "Good organic traffic potential"
        elif dr >= 10:
            return "Moderate traffic quality"
        else:
            return "Building traffic foundation"

    def _assess_growth_potential_traffic(self, dr: int) -> str:
        """Assess traffic growth potential."""
        if dr >= 25:
            return "Strong foundation for 2-3x growth"
        elif dr >= 15:
            return "Good potential for 3-5x growth"
        else:
            return "Excellent potential for 5-10x growth"

    def _format_comprehensive_seo_metrics(self, valuation: Dict[str, Any]) -> Dict[str, Any]:
        """Format comprehensive SEO metrics."""
        return {
            'domain_rating': valuation.get('dr', 0),
            'domain_authority': valuation.get('da', 0),
            'referring_domains': valuation.get('ref_domains', 0),
            'spam_score': f"{valuation.get('spam_pct', 0)}%",
            'backlink_quality': self._assess_backlink_quality(valuation),
            'seo_opportunities': self._identify_seo_opportunities(valuation),
            'keyword_potential': self._assess_keyword_potential(valuation)
        }

    def _assess_backlink_quality(self, valuation: Dict[str, Any]) -> str:
        """Assess backlink quality."""
        spam_pct = valuation.get('spam_pct', 100)
        dr = valuation.get('dr', 0)

        if spam_pct < 5 and dr >= 20:
            return "Excellent - Clean, high-authority links"
        elif spam_pct < 10 and dr >= 15:
            return "Good - Quality link profile"
        elif spam_pct < 20:
            return "Fair - Some cleanup recommended"
        else:
            return "Needs review - Link audit suggested"

    def _identify_seo_opportunities(self, valuation: Dict[str, Any]) -> List[str]:
        """Identify SEO improvement opportunities."""
        opportunities = [
            "Content expansion and optimization",
            "Internal linking structure improvement",
            "Technical SEO enhancements",
            "Local SEO optimization (if applicable)"
        ]

        dr = valuation.get('dr', 0)
        if dr < 30:
            opportunities.append("Link building campaign potential")

        return opportunities

    def _assess_keyword_potential(self, valuation: Dict[str, Any]) -> str:
        """Assess keyword ranking potential."""
        dr = valuation.get('dr', 0)

        if dr >= 30:
            return "High potential for competitive keywords"
        elif dr >= 20:
            return "Good potential for medium-competition keywords"
        elif dr >= 10:
            return "Best suited for long-tail keywords"
        else:
            return "Focus on low-competition, niche keywords"

    def _generate_competitive_positioning(self, domain: str, valuation: Dict[str, Any]) -> Dict[str, Any]:
        """Generate competitive positioning analysis."""
        niche = valuation.get('niche_tag', 'business')
        dr = valuation.get('dr', 0)

        return {
            'market_position': self._determine_market_position(dr),
            'competitive_advantages': self._identify_competitive_advantages(domain, valuation),
            'differentiation_opportunities': self._suggest_differentiation(niche),
            'market_entry_strategy': self._suggest_market_entry(dr, niche)
        }

    def _determine_market_position(self, dr: int) -> str:
        """Determine market position based on authority."""
        if dr >= 40:
            return "Market leader potential"
        elif dr >= 25:
            return "Strong competitor position"
        elif dr >= 15:
            return "Established player"
        else:
            return "Market entrant with growth potential"

    def _identify_competitive_advantages(self, domain: str, valuation: Dict[str, Any]) -> List[str]:
        """Identify competitive advantages."""
        advantages = []

        dr = valuation.get('dr', 0)
        if dr >= 20:
            advantages.append("Established domain authority")

        spam_pct = valuation.get('spam_pct', 100)
        if spam_pct < 10:
            advantages.append("Clean backlink profile")

        if len(domain.split('.')[0]) <= 12:
            advantages.append("Brandable domain name")

        advantages.extend([
            "First-mover advantage in niche positioning",
            "SEO foundation already established",
            "Immediate development capability"
        ])

        return advantages

    def _suggest_differentiation(self, niche: str) -> List[str]:
        """Suggest differentiation strategies."""
        strategies = {
            'business': [
                "Focus on specific business size (SMB, enterprise)",
                "Industry-specific solutions",
                "Geographic specialization"
            ],
            'technology': [
                "Cutting-edge tech focus",
                "Beginner-friendly approach",
                "Enterprise vs. consumer focus"
            ],
            'health': [
                "Age-specific health solutions",
                "Preventive vs. treatment focus",
                "Alternative medicine angle"
            ]
        }

        return strategies.get(niche.lower(), [
            "Unique value proposition development",
            "Specialized service offerings",
            "Premium positioning strategy"
        ])

    def _suggest_market_entry(self, dr: int, niche: str) -> str:
        """Suggest market entry strategy."""
        if dr >= 25:
            return f"Direct competition with established {niche} leaders"
        elif dr >= 15:
            return f"Target underserved segments in {niche} market"
        else:
            return f"Build authority through niche specialization in {niche}"

    def _analyze_growth_potential(self, domain: str, valuation: Dict[str, Any], content: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze growth potential for the domain."""
        return {
            'short_term': self._assess_short_term_growth(valuation),
            'medium_term': self._assess_medium_term_growth(valuation, content),
            'long_term': self._assess_long_term_growth(domain, valuation),
            'growth_catalysts': self._identify_growth_catalysts(content),
            'scaling_timeline': self._create_scaling_timeline(valuation)
        }

    def _assess_short_term_growth(self, valuation: Dict[str, Any]) -> str:
        """Assess 3-6 month growth potential."""
        dr = valuation.get('dr', 0)

        if dr >= 20:
            return "Immediate monetization possible, 50-100% traffic growth"
        elif dr >= 10:
            return "Quick wins available, 100-200% traffic growth potential"
        else:
            return "Foundation building phase, 200-500% growth possible"

    def _assess_medium_term_growth(self, valuation: Dict[str, Any], content: Dict[str, Any]) -> str:
        """Assess 6-18 month growth potential."""
        business_model = content.get('business_model', 'affiliate')

        growth_map = {
            'affiliate': "Establish authority, build email list, 3-5x revenue growth",
            'leadgen': "Scale lead generation, expand services, 5-10x revenue growth",
            'saas': "Product development, user acquisition, 10-20x growth potential"
        }

        return growth_map.get(business_model, "Steady growth with optimization")

    def _assess_long_term_growth(self, domain: str, valuation: Dict[str, Any]) -> str:
        """Assess 18+ month growth potential."""
        niche = valuation.get('niche_tag', 'business')

        return f"Market leadership potential in {niche} sector, acquisition target possibility"

    def _identify_growth_catalysts(self, content: Dict[str, Any]) -> List[str]:
        """Identify key growth catalysts."""
        business_model = content.get('business_model', 'affiliate')

        catalysts = {
            'affiliate': [
                "Email list building",
                "Content marketing expansion",
                "Social media presence",
                "Influencer partnerships"
            ],
            'leadgen': [
                "Geographic expansion",
                "Service category expansion",
                "Premium service tiers",
                "Partnership development"
            ],
            'saas': [
                "Product feature expansion",
                "Market segment expansion",
                "Integration partnerships",
                "Enterprise sales development"
            ]
        }

        return catalysts.get(business_model, catalysts['affiliate'])

    def _create_scaling_timeline(self, valuation: Dict[str, Any]) -> Dict[str, str]:
        """Create scaling timeline."""
        return {
            "Month 1-3": "Foundation setup, initial optimization",
            "Month 4-6": "Content expansion, traffic growth",
            "Month 7-12": "Revenue optimization, scaling strategies",
            "Month 13-18": "Market expansion, advanced features",
            "Month 19+": "Market leadership, exit opportunities"
        }

    def _suggest_marketing_assets(self, content: Dict[str, Any]) -> List[Dict[str, str]]:
        """Suggest marketing assets to include."""
        return [
            {"type": "Logo Design", "description": "Professional brand identity package"},
            {"type": "Content Templates", "description": "Ready-to-use content frameworks"},
            {"type": "Email Templates", "description": "Marketing email sequences"},
            {"type": "Social Media Kit", "description": "Social media post templates"},
            {"type": "SEO Guide", "description": "Niche-specific SEO strategy"},
            {"type": "Monetization Blueprint", "description": "Step-by-step revenue guide"}
        ]

    def _calculate_roi_projections(self, valuation: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate detailed ROI projections."""
        price = valuation.get('predicted_price', 500)
        dr = valuation.get('dr', 0)

        # Conservative monthly revenue estimate
        monthly_revenue = max(50, dr * 20)

        return {
            "investment": f"${price:,.0f}",
            "monthly_revenue_y1": f"${monthly_revenue:,.0f}",
            "annual_revenue_y1": f"${monthly_revenue * 12:,.0f}",
            "roi_y1": f"{(monthly_revenue * 12 / price * 100):.0f}%",
            "break_even": f"{price / monthly_revenue:.0f} months",
            "3_year_value": f"${price * 3:.0f}+"
        }

    def _generate_risk_disclosure(self, valuation: Dict[str, Any]) -> List[str]:
        """Generate risk disclosure statements."""
        return [
            "Domain investments carry inherent market risks",
            "Revenue projections are estimates based on historical data",
            "SEO rankings can fluctuate due to algorithm changes",
            "Market conditions may affect monetization potential",
            "Success depends on implementation and market execution"
        ]

    def _calculate_listing_score(self, valuation: Dict[str, Any], content: Dict[str, Any]) -> float:
        """Calculate listing optimization score."""
        score = 0.0

        # Domain quality (40% weight)
        dr = valuation.get('dr', 0)
        score += (dr / 100) * 0.4

        # Pricing strategy (20% weight)
        price = valuation.get('predicted_price', 500)
        if 100 <= price <= 1000:
            score += 0.2
        elif price < 100 or price > 2000:
            score += 0.1
        else:
            score += 0.15

        # Content quality (20% weight)
        if content.get('business_model'):
            score += 0.1
        if content.get('niche'):
            score += 0.1

        # Market factors (20% weight)
        spam_pct = valuation.get('spam_pct', 100)
        if spam_pct < 10:
            score += 0.2
        elif spam_pct < 20:
            score += 0.1

        return min(1.0, score)
    
    def _generate_listing_title(self, domain: str, valuation: Dict[str, Any]) -> str:
        """Create compelling listing title."""
        dr = valuation.get('dr', 0)
        niche = valuation.get('niche_tag', 'business')
        
        if dr >= 30:
            return f"{domain} - High Authority {niche.title()} Domain (DR{dr}+)"
        elif dr >= 15:
            return f"{domain} - Established {niche.title()} Domain with Clean Backlinks"
        else:
            return f"{domain} - Brandable {niche.title()} Domain Ready for Development"
    
    def _generate_listing_description(self, domain: str, valuation: Dict[str, Any], 
                                    content: Dict[str, Any]) -> str:
        """Create detailed listing description."""
        return f"""
**{domain}** - Premium domain opportunity in the {valuation.get('niche_tag', 'business')} sector.

**Key Highlights:**
• Domain Rating: {valuation.get('dr', 'N/A')}
• Domain Authority: {valuation.get('da', 'N/A')}  
• Referring Domains: {valuation.get('ref_domains', 'N/A')}
• Clean backlink profile with minimal spam
• Aged domain with established authority

**Monetization Potential:**
{content.get('business_model', 'affiliate').title()} model with immediate revenue opportunities.

**Perfect For:**
• {content.get('niche', 'Business')} professionals
• SEO projects requiring domain authority
• Brand development and expansion
• Affiliate marketing ventures

**Included:**
• Complete domain transfer
• Backlink analysis report
• Suggested monetization strategy
• Ready-to-use landing page template

This domain represents excellent value with strong SEO metrics and clear monetization path.
Contact for any questions or additional information.
        """.strip()
    
    def _determine_category(self, domain: str, content: Dict[str, Any]) -> str:
        """Determine appropriate marketplace category."""
        business_model = content.get('business_model', 'affiliate')
        niche = content.get('niche', 'general')
        
        category_map = {
            ('tech', 'saas'): 'Software & Technology',
            ('health', 'affiliate'): 'Health & Medical',
            ('finance', 'leadgen'): 'Finance & Business',
            ('business', 'leadgen'): 'Business Services'
        }
        
        return category_map.get((niche, business_model), 'General Business')
    
    def _extract_key_features(self, valuation: Dict[str, Any], 
                            content: Dict[str, Any]) -> List[str]:
        """Extract key selling points."""
        features = []
        
        if valuation.get('dr', 0) >= 20:
            features.append(f"High Domain Rating ({valuation['dr']})")
            
        if valuation.get('ref_domains', 0) >= 50:
            features.append(f"Strong backlink profile ({valuation['ref_domains']} RDs)")
            
        if valuation.get('spam_pct', 100) < 10:
            features.append("Clean, spam-free backlink profile")
            
        features.append(f"Optimized for {content.get('niche', 'business')} niche")
        features.append("Ready-to-monetize landing page included")
        
        return features
    
    def _describe_monetization(self, business_model: str) -> str:
        """Describe monetization strategy."""
        strategies = {
            'affiliate': "Affiliate marketing with product recommendations and comparison content",
            'leadgen': "Lead generation through contact forms and service inquiries",
            'saas': "Software-as-a-Service platform with subscription revenue model",
            'ecommerce': "E-commerce store with product sales and transactions",
            'ads': "Advertising revenue through display ads and sponsored content"
        }
        
        return strategies.get(business_model, strategies['affiliate'])
    
    def _format_traffic_info(self, valuation: Dict[str, Any]) -> str:
        """Format traffic information."""
        traffic = valuation.get('traffic_est', 0)
        if traffic > 1000:
            return f"Estimated monthly organic traffic: {traffic:,} visitors"
        else:
            return "Traffic potential based on domain authority and niche relevance"
    
    def _format_seo_metrics(self, valuation: Dict[str, Any]) -> Dict[str, Any]:
        """Format SEO metrics for listing."""
        return {
            'domain_rating': valuation.get('dr', 0),
            'domain_authority': valuation.get('da', 0),
            'referring_domains': valuation.get('ref_domains', 0),
            'backlinks': valuation.get('backlinks', 0),
            'spam_score': valuation.get('spam_pct', 0)
        }