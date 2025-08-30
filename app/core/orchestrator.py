# app/core/orchestrator.py
"""
Agent orchestration system for automated domain reselling workflow.
Coordinates multiple AI agents to automate the entire pipeline.
"""

from __future__ import annotations
import asyncio
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import json
import logging

from .agents import (
    IntelligentSourcingAgent, 
    SmartContentAgent, 
    RiskAssessmentAgent, 
    AutomatedMarketingAgent
)
from .scraping_agents import UniversalScrapingOrchestrator
from .marketplace_agents import MarketplaceOrchestrator
from .outreach_agents import OutreachOrchestrator
from .domains import normalize_domain, is_candidate
from .valuation import predict_price, sale_probability, tag_business_model
from ..sitebuilder.builder import build_site, pack_flippa

# Optional Prometheus business metrics
try:
    from prometheus_client import Counter
    PIPELINE_RUN_TOTAL = Counter(
        "pipeline_runs_total",
        "Total pipeline runs by outcome",
        ["outcome"],
        multiprocess_mode="livesum",
    )
    DOMAIN_PROCESSED_TOTAL = Counter(
        "domains_processed_total",
        "Domains processed by outcome",
        ["outcome"],
        multiprocess_mode="livesum",
    )
except Exception:
    PIPELINE_RUN_TOTAL = None  # type: ignore
    DOMAIN_PROCESSED_TOTAL = None  # type: ignore

@dataclass
class WorkflowConfig:
    """Configuration for automated workflow."""
    budget: float = 500.0
    target_niche: str = "business"
    min_dr: int = 15
    max_risk_score: float = 0.6
    auto_build_sites: bool = True
    auto_create_listings: bool = True
    auto_list_marketplaces: bool = False
    auto_social_promotion: bool = False
    auto_email_outreach: bool = False
    enable_scraping: bool = True
    max_domains_per_batch: int = 5

@dataclass
class ProcessingResult:
    """Result of processing a single domain."""
    domain: str
    success: bool
    valuation: Dict[str, Any]
    content: Dict[str, Any]
    risk_assessment: Dict[str, Any]
    site_path: Optional[str]
    flippa_package: Optional[str]
    listing_data: Dict[str, Any]
    processing_time: float
    errors: List[str]

class DomainResellOrchestrator:
    """Main orchestration system coordinating all agents."""
    
    def __init__(self, config: WorkflowConfig):
        self.config = config

        # Initialize workflow state first (needed for logging)
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.results: List[ProcessingResult] = []

        # Now setup logging with session_id available
        self.logger = self._setup_logging()

        # Initialize core agents
        agent_config = self._build_agent_config()
        self.sourcing_agent = IntelligentSourcingAgent(agent_config)
        self.content_agent = SmartContentAgent(agent_config)
        self.risk_agent = RiskAssessmentAgent(agent_config)
        self.marketing_agent = AutomatedMarketingAgent(agent_config)

        # Initialize advanced agents
        if config.enable_scraping:
            self.scraping_orchestrator = UniversalScrapingOrchestrator(agent_config)
        else:
            self.scraping_orchestrator = None

        if config.auto_list_marketplaces:
            self.marketplace_orchestrator = MarketplaceOrchestrator(agent_config)
        else:
            self.marketplace_orchestrator = None

        if config.auto_social_promotion or config.auto_email_outreach:
            self.outreach_orchestrator = OutreachOrchestrator(agent_config)
        else:
            self.outreach_orchestrator = None
        
    def run_full_pipeline(self) -> Dict[str, Any]:
        """Execute complete domain reselling pipeline."""
        self.logger.info(f"Starting full pipeline - Session: {self.session_id}")
        
        pipeline_start = datetime.now()
        
        try:
            # Phase 1: Enhanced Domain Discovery
            self.logger.info("Phase 1: Discovering domain opportunities...")
            
            # Use scraping if enabled for comprehensive search
            if self.scraping_orchestrator:
                self.logger.info("Running comprehensive scraping search...")
                scraping_results = self.scraping_orchestrator.comprehensive_domain_search(
                    self.config.target_niche,
                    self.config.budget,
                    include_social=True
                )
                
                # Extract domains from scraping results
                opportunities = self._extract_opportunities_from_scraping(scraping_results)
                self.logger.info(f"Scraping found {len(opportunities)} total opportunities")
            else:
                # Fallback to basic sourcing
                opportunities = self.sourcing_agent.discover_opportunities(
                    self.config.target_niche, 
                    self.config.budget
                )
            
            if not opportunities:
                try:
                    if PIPELINE_RUN_TOTAL is not None:
                        PIPELINE_RUN_TOTAL.labels(outcome="empty").inc()
                except Exception:
                    pass
                return self._build_pipeline_result([], "No suitable opportunities found", pipeline_start)
            
            # Limit batch size
            selected_domains = opportunities[:self.config.max_domains_per_batch]
            self.logger.info(f"Selected {len(selected_domains)} domains for processing")
            
            # Phase 2: Process each domain
            self.logger.info("Phase 2: Processing selected domains...")
            for domain_data in selected_domains:
                result = self._process_single_domain(domain_data)
                self.results.append(result)
                try:
                    if DOMAIN_PROCESSED_TOTAL is not None:
                        DOMAIN_PROCESSED_TOTAL.labels(outcome="success" if result.success else "failure").inc()
                except Exception:
                    pass
                
                if result.success:
                    self.logger.info(f"Successfully processed: {result.domain}")
                else:
                    self.logger.warning(f"Failed to process: {result.domain} - {result.errors}")
            
            # Phase 3: Marketplace Listing (if enabled)
            if self.config.auto_list_marketplaces and self.marketplace_orchestrator:
                self.logger.info("Phase 3: Listing domains on marketplaces...")
                successful_domains = [r for r in self.results if r.success]
                
                if successful_domains:
                    # Initialize marketplace agents
                    marketplace_init = self.marketplace_orchestrator.initialize_agents()
                    self.logger.info(f"Initialized marketplaces: {list(marketplace_init.keys())}")
                    
                    # Prepare domains for listing
                    listing_domains = []
                    for result in successful_domains:
                        listing_domains.append({
                            'domain': result.domain,
                            'title': result.listing_data.get('title', f"{result.domain} - Premium Domain"),
                            'description': result.listing_data.get('description', ''),
                            'price': result.valuation.get('predicted_price', 500),
                            'features': result.listing_data.get('features', []),
                            'marketplaces': ['flippa']  # Can be configured
                        })
                    
                    # List domains
                    marketplace_results = self.marketplace_orchestrator.bulk_list_domains(listing_domains)
                    self.logger.info(f"Listed {len([r for r in marketplace_results if r.success])} domains successfully")
            
            # Phase 4: Social Media and Email Outreach (if enabled)
            if (self.config.auto_social_promotion or self.config.auto_email_outreach) and self.outreach_orchestrator:
                self.logger.info("Phase 4: Running outreach campaigns...")
                
                # Initialize outreach agents
                outreach_init = self.outreach_orchestrator.initialize_agents()
                self.logger.info(f"Initialized outreach platforms: {list(outreach_init.keys())}")
                
                successful_domains = [r.domain for r in self.results if r.success]
                
                # Social media campaign
                if self.config.auto_social_promotion and successful_domains:
                    social_results = self.outreach_orchestrator.run_social_media_campaign(
                        self.config.target_niche, 
                        successful_domains
                    )
                    self.logger.info(f"Social media outreach: {len([r for r in social_results if r.success])} successful actions")
                
                # Email outreach (requires prospect list - would be configured)
                if self.config.auto_email_outreach and successful_domains:
                    # This would require a configured prospect list
                    prospects = self._get_configured_prospects()  # Would come from config/database
                    if prospects:
                        domain_data = [
                            {
                                'domain': r.domain,
                                'niche': self.config.target_niche,
                                'price': r.valuation.get('predicted_price', 500)
                            } for r in self.results if r.success
                        ]
                        
                        email_results = self.outreach_orchestrator.send_domain_inquiry_emails(
                            domain_data, prospects
                        )
                        self.logger.info(f"Email outreach: {len([r for r in email_results if r.success])} emails sent")
            
            # Phase 5: Generate summary
            summary = self._generate_pipeline_summary()
            
            try:
                if PIPELINE_RUN_TOTAL is not None:
                    PIPELINE_RUN_TOTAL.labels(outcome="completed").inc()
            except Exception:
                pass
            return self._build_pipeline_result(self.results, "Pipeline completed successfully", pipeline_start, summary)
            
        except Exception as e:
            self.logger.error(f"Pipeline failed: {str(e)}")
            try:
                if PIPELINE_RUN_TOTAL is not None:
                    PIPELINE_RUN_TOTAL.labels(outcome="failed").inc()
            except Exception:
                pass
            return self._build_pipeline_result(self.results, f"Pipeline failed: {str(e)}", pipeline_start)
    
    def _process_single_domain(self, domain_data: Dict[str, Any]) -> ProcessingResult:
        """Process a single domain through all stages."""
        domain = domain_data['domain']
        start_time = datetime.now()
        errors = []
        
        try:
            # Stage 1: Enhanced valuation
            valuation = self._enhanced_valuation(domain_data)
            
            # Stage 2: Risk assessment
            risk_assessment = self.risk_agent.assess_domain_risks(domain, domain_data)
            
            # Check if domain passes risk threshold
            if risk_assessment['overall_risk_score'] > self.config.max_risk_score:
                return ProcessingResult(
                    domain=domain,
                    success=False,
                    valuation=valuation,
                    content={},
                    risk_assessment=risk_assessment,
                    site_path=None,
                    flippa_package=None,
                    listing_data={},
                    processing_time=(datetime.now() - start_time).total_seconds(),
                    errors=[f"Risk score too high: {risk_assessment['overall_risk_score']:.2f}"]
                )
            
            # Stage 3: Content generation
            business_model = tag_business_model(domain)
            content = self.content_agent.generate_site_content(domain, self.config.target_niche, business_model)
            
            # Stage 4: Site building (if enabled)
            site_path = None
            if self.config.auto_build_sites:
                try:
                    site_dir = build_site(domain, business_model, content)
                    site_path = str(site_dir)
                    self.logger.info(f"Built site for {domain} at {site_path}")
                except Exception as e:
                    errors.append(f"Site building failed: {str(e)}")
            
            # Stage 5: Flippa packaging
            flippa_package = None
            if site_path:
                try:
                    package_path = pack_flippa(domain, valuation)
                    flippa_package = str(package_path)
                    self.logger.info(f"Created Flippa package: {flippa_package}")
                except Exception as e:
                    errors.append(f"Flippa packaging failed: {str(e)}")
            
            # Stage 6: Listing creation (if enabled)
            listing_data = {}
            if self.config.auto_create_listings:
                try:
                    listing_data = self.marketing_agent.create_flippa_listing(domain, valuation, content)
                    self.logger.info(f"Generated listing data for {domain}")
                except Exception as e:
                    errors.append(f"Listing creation failed: {str(e)}")
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return ProcessingResult(
                domain=domain,
                success=len(errors) == 0,
                valuation=valuation,
                content=content,
                risk_assessment=risk_assessment,
                site_path=site_path,
                flippa_package=flippa_package,
                listing_data=listing_data,
                processing_time=processing_time,
                errors=errors
            )
            
        except Exception as e:
            self.logger.error(f"Error processing {domain}: {str(e)}")
            return ProcessingResult(
                domain=domain,
                success=False,
                valuation={},
                content={},
                risk_assessment={},
                site_path=None,
                flippa_package=None,
                listing_data={},
                processing_time=(datetime.now() - start_time).total_seconds(),
                errors=[f"Processing failed: {str(e)}"]
            )
    
    def _enhanced_valuation(self, domain_data: Dict[str, Any]) -> Dict[str, Any]:
        """Enhanced valuation incorporating market intelligence."""
        base_valuation = {
            'domain': domain_data['domain'],
            'predicted_price': predict_price(domain_data),
            'sale_probability': sale_probability(domain_data),
            'niche_tag': tag_business_model(domain_data['domain']),
            **domain_data
        }
        
        # Add market intelligence if available
        if 'market_intelligence' in domain_data:
            intel = domain_data['market_intelligence']
            base_valuation.update({
                'market_trend': intel.market_trend,
                'competition_level': intel.competition_level,
                'comparable_sales': intel.comparable_sales,
                'confidence_score': intel.confidence
            })
        
        return base_valuation
    
    def _generate_pipeline_summary(self) -> Dict[str, Any]:
        """Generate comprehensive pipeline summary."""
        successful = [r for r in self.results if r.success]
        failed = [r for r in self.results if not r.success]
        
        total_investment = sum(r.valuation.get('price', 0) for r in successful)
        projected_revenue = sum(r.valuation.get('predicted_price', 0) for r in successful)
        avg_processing_time = sum(r.processing_time for r in self.results) / len(self.results) if self.results else 0
        
        return {
            'total_processed': len(self.results),
            'successful': len(successful),
            'failed': len(failed),
            'success_rate': len(successful) / len(self.results) if self.results else 0,
            'total_investment': total_investment,
            'projected_revenue': projected_revenue,
            'projected_roi': ((projected_revenue - total_investment) / total_investment * 100) if total_investment > 0 else 0,
            'avg_processing_time': round(avg_processing_time, 2),
            'domains_processed': [r.domain for r in successful],
            'failed_domains': {r.domain: r.errors for r in failed},
            'risk_distribution': self._analyze_risk_distribution(),
            'niche_breakdown': self._analyze_niche_breakdown()
        }
    
    def _analyze_risk_distribution(self) -> Dict[str, int]:
        """Analyze risk level distribution."""
        distribution = {'MINIMAL': 0, 'LOW': 0, 'MEDIUM': 0, 'HIGH': 0}
        
        for result in self.results:
            if result.risk_assessment:
                risk_level = result.risk_assessment.get('risk_level', 'UNKNOWN')
                if risk_level in distribution:
                    distribution[risk_level] += 1
        
        return distribution
    
    def _analyze_niche_breakdown(self) -> Dict[str, int]:
        """Analyze processed domains by niche."""
        breakdown = {}
        
        for result in self.results:
            niche = result.valuation.get('niche_tag', 'unknown')
            breakdown[niche] = breakdown.get(niche, 0) + 1
        
        return breakdown
    
    def _build_agent_config(self) -> Dict[str, Any]:
        """Build configuration for agents."""
        return {
            'min_dr': self.config.min_dr,
            'max_risk_score': self.config.max_risk_score,
            'target_niche': self.config.target_niche,
            'budget': self.config.budget,
            'session_id': self.session_id
        }
    
    def _build_pipeline_result(self, results: List[ProcessingResult], 
                             status: str, start_time: datetime, 
                             summary: Dict[str, Any] = None) -> Dict[str, Any]:
        """Build final pipeline result."""
        return {
            'session_id': self.session_id,
            'status': status,
            'started_at': start_time.isoformat(),
            'completed_at': datetime.now().isoformat(),
            'total_duration': (datetime.now() - start_time).total_seconds(),
            'config': asdict(self.config),
            'results': [asdict(r) for r in results],
            'summary': summary or {}
        }
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for the orchestrator."""
        logger = logging.getLogger(f'orchestrator_{self.session_id}')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def _extract_opportunities_from_scraping(self, scraping_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract domain opportunities from scraping results."""
        opportunities = []
        
        # Extract from different scraping sources
        results = scraping_results.get('results', {})
        
        # Expired domains
        expired_result = results.get('expired_domains')
        if expired_result and expired_result.success:
            for domain in expired_result.data.get('domains', []):
                opportunities.append(domain)
        
        # Auctions
        auction_result = results.get('auctions')
        if auction_result and auction_result.success:
            for auction in auction_result.data.get('auctions', []):
                opportunities.append({
                    'domain': auction['domain'],
                    'price': auction.get('current_bid', 0),
                    'source': 'auction',
                    'time_left': auction.get('time_left', ''),
                    'dr': 0,  # Would need to be enriched
                    'da': 0,
                    'ref_domains': 0
                })
        
        # Marketplace domains
        marketplace_result = results.get('marketplace')
        if marketplace_result and marketplace_result.success:
            for domain in marketplace_result.data.get('domains', []):
                opportunities.append(domain)
        
        return opportunities
    
    def _get_configured_prospects(self) -> List[Dict[str, Any]]:
        """Get prospect list from configuration."""
        # This would typically come from a database or configuration file
        # For now, return empty list - would be configured in production
        return []
    
    def export_results(self, format: str = 'json') -> str:
        """Export results in specified format."""
        if format.lower() == 'json':
            return json.dumps([asdict(r) for r in self.results], indent=2)
        elif format.lower() == 'csv':
            import csv
            import io
            
            output = io.StringIO()
            if self.results:
                writer = csv.DictWriter(output, fieldnames=asdict(self.results[0]).keys())
                writer.writeheader()
                for result in self.results:
                    writer.writerow(asdict(result))
            
            return output.getvalue()
        else:
            raise ValueError(f"Unsupported format: {format}")

# Factory function for easy orchestrator creation
def create_orchestrator(
    niche: str = "business",
    budget: float = 500.0,
    min_dr: int = 15,
    max_risk: float = 0.6,
    auto_build: bool = True,
    auto_list: bool = True,
    auto_marketplace: bool = False,
    auto_social: bool = False,
    auto_email: bool = False,
    enable_scraping: bool = True,
    max_batch: int = 5
) -> DomainResellOrchestrator:
    """Factory function to create configured orchestrator."""
    config = WorkflowConfig(
        target_niche=niche,
        budget=budget,
        min_dr=min_dr,
        max_risk_score=max_risk,
        auto_build_sites=auto_build,
        auto_create_listings=auto_list,
        auto_list_marketplaces=auto_marketplace,
        auto_social_promotion=auto_social,
        auto_email_outreach=auto_email,
        enable_scraping=enable_scraping,
        max_domains_per_batch=max_batch
    )
    
    return DomainResellOrchestrator(config)
