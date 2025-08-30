# app/core/ai_features.py
"""
Advanced AI features for domain reseller application.
Integrates GPT models for content generation, market analysis, and intelligent recommendations.
"""

import openai
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, asdict
from enum import Enum
import re
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor
import time

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

class AIModelType(Enum):
    """Types of AI models available."""
    GPT_4 = "gpt-4"
    GPT_4_TURBO = "gpt-4-turbo-preview"
    GPT_3_5_TURBO = "gpt-3.5-turbo"
    GPT_4_VISION = "gpt-4-vision-preview"

class AITaskType(Enum):
    """Types of AI tasks."""
    CONTENT_GENERATION = "content_generation"
    MARKET_ANALYSIS = "market_analysis"
    DOMAIN_VALUATION = "domain_valuation"
    RISK_ASSESSMENT = "risk_assessment"
    INVESTMENT_ADVICE = "investment_advice"
    TREND_PREDICTION = "trend_prediction"
    COMPETITIVE_ANALYSIS = "competitive_analysis"
    SEO_OPTIMIZATION = "seo_optimization"

@dataclass
class AIRequest:
    """AI request data structure."""
    task_type: AITaskType
    prompt: str
    context: Dict[str, Any]
    model: AIModelType
    max_tokens: int
    temperature: float
    user_id: Optional[str] = None
    request_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'task_type': self.task_type.value,
            'prompt': self.prompt,
            'context': self.context,
            'model': self.model.value,
            'max_tokens': self.max_tokens,
            'temperature': self.temperature,
            'user_id': self.user_id,
            'request_id': self.request_id
        }

@dataclass
class AIResponse:
    """AI response data structure."""
    request_id: str
    task_type: AITaskType
    content: str
    confidence_score: float
    processing_time: float
    tokens_used: int
    model_used: AIModelType
    timestamp: datetime
    metadata: Dict[str, Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'request_id': self.request_id,
            'task_type': self.task_type.value,
            'content': self.content,
            'confidence_score': self.confidence_score,
            'processing_time': self.processing_time,
            'tokens_used': self.tokens_used,
            'model_used': self.model_used.value,
            'timestamp': self.timestamp.isoformat(),
            'metadata': self.metadata or {}
        }

class AIContentGenerator:
    """Advanced AI-powered content generation."""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.client = None
        self.logger = logging.getLogger('ai.content_generator')
        
        if OPENAI_AVAILABLE and api_key:
            self.client = OpenAI(api_key=api_key)
        
    def generate_domain_description(self, domain: str, niche: str, business_model: str) -> Dict[str, Any]:
        """Generate compelling domain description using AI."""
        prompt = f"""
        Create a compelling, professional description for the domain "{domain}" in the {niche} niche 
        with a {business_model} business model. The description should:
        
        1. Highlight the domain's brandability and memorability
        2. Explain its commercial potential in the {niche} industry
        3. Suggest specific use cases for the {business_model} model
        4. Include SEO-friendly keywords naturally
        5. Be 150-200 words, professional yet engaging
        6. Focus on investment value and market opportunity
        
        Format as JSON with keys: description, key_benefits, use_cases, seo_keywords
        """
        
        return self._make_ai_request(
            AIRequest(
                task_type=AITaskType.CONTENT_GENERATION,
                prompt=prompt,
                context={'domain': domain, 'niche': niche, 'business_model': business_model},
                model=AIModelType.GPT_4_TURBO,
                max_tokens=500,
                temperature=0.7
            )
        )
    
    def generate_marketing_copy(self, domain: str, valuation: Dict[str, Any]) -> Dict[str, Any]:
        """Generate marketing copy for domain listings."""
        prompt = f"""
        Create high-converting marketing copy for selling the domain "{domain}". 
        
        Domain details:
        - Estimated value: ${valuation.get('predicted_price', 'N/A')}
        - Domain Rating: {valuation.get('dr', 'N/A')}
        - Niche: {valuation.get('niche_tag', 'General')}
        
        Generate:
        1. Compelling headline (under 60 characters)
        2. Persuasive description (200-250 words)
        3. Key selling points (5 bullet points)
        4. Call-to-action text
        5. Urgency/scarcity elements
        
        Focus on ROI potential, brandability, and market opportunity.
        Format as JSON with keys: headline, description, selling_points, cta, urgency_text
        """
        
        return self._make_ai_request(
            AIRequest(
                task_type=AITaskType.CONTENT_GENERATION,
                prompt=prompt,
                context={'domain': domain, 'valuation': valuation},
                model=AIModelType.GPT_4_TURBO,
                max_tokens=600,
                temperature=0.8
            )
        )
    
    def generate_seo_content(self, domain: str, niche: str, target_keywords: List[str]) -> Dict[str, Any]:
        """Generate SEO-optimized content for domain landing pages."""
        keywords_str = ", ".join(target_keywords)
        
        prompt = f"""
        Create SEO-optimized content for a landing page for domain "{domain}" in the {niche} niche.
        
        Target keywords: {keywords_str}
        
        Generate:
        1. SEO title (under 60 characters, include primary keyword)
        2. Meta description (under 160 characters, compelling with CTA)
        3. H1 heading (engaging, keyword-rich)
        4. 3 H2 subheadings for content sections
        5. 300-word content body (naturally incorporate keywords)
        6. FAQ section (5 questions with answers)
        7. Internal linking suggestions
        
        Optimize for search engines while maintaining readability and user engagement.
        Format as JSON with appropriate keys.
        """
        
        return self._make_ai_request(
            AIRequest(
                task_type=AITaskType.SEO_OPTIMIZATION,
                prompt=prompt,
                context={'domain': domain, 'niche': niche, 'keywords': target_keywords},
                model=AIModelType.GPT_4_TURBO,
                max_tokens=800,
                temperature=0.6
            )
        )

class AIMarketAnalyst:
    """AI-powered market analysis and trend prediction."""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.client = None
        self.logger = logging.getLogger('ai.market_analyst')
        
        if OPENAI_AVAILABLE and api_key:
            self.client = OpenAI(api_key=api_key)
    
    def analyze_market_trends(self, niche: str, portfolio_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze market trends using AI."""
        # Prepare portfolio summary for AI analysis
        portfolio_summary = self._prepare_portfolio_summary(portfolio_data, niche)
        
        prompt = f"""
        Analyze the {niche} domain market trends based on the following portfolio data:
        
        {portfolio_summary}
        
        Provide analysis on:
        1. Current market sentiment (bullish/bearish/neutral)
        2. Price trends and patterns
        3. Emerging opportunities in this niche
        4. Risk factors to consider
        5. 6-month market outlook
        6. Investment recommendations
        7. Competitive landscape analysis
        
        Base your analysis on domain performance patterns, ROI trends, and market indicators.
        Format as JSON with detailed insights for each section.
        """
        
        return self._make_ai_request(
            AIRequest(
                task_type=AITaskType.MARKET_ANALYSIS,
                prompt=prompt,
                context={'niche': niche, 'portfolio_data': portfolio_data},
                model=AIModelType.GPT_4_TURBO,
                max_tokens=1000,
                temperature=0.3
            )
        )
    
    def predict_domain_performance(self, domain: str, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Predict domain performance using AI analysis."""
        prompt = f"""
        Analyze the domain "{domain}" and predict its investment performance.
        
        Current metrics:
        - Domain Rating: {metrics.get('dr', 'N/A')}
        - Domain Authority: {metrics.get('da', 'N/A')}
        - Referring Domains: {metrics.get('ref_domains', 'N/A')}
        - Spam Score: {metrics.get('spam_pct', 'N/A')}%
        - Current Price: ${metrics.get('price', 'N/A')}
        - Niche: {metrics.get('niche', 'General')}
        
        Provide predictions for:
        1. 6-month price appreciation potential (percentage)
        2. Likelihood of sale within 12 months (percentage)
        3. Expected ROI range (min-max percentage)
        4. Risk assessment (low/medium/high with reasons)
        5. Optimal selling strategy
        6. Market timing recommendations
        7. Comparable domain analysis
        
        Base predictions on domain quality, market trends, and historical performance patterns.
        Format as JSON with numerical predictions and detailed reasoning.
        """
        
        return self._make_ai_request(
            AIRequest(
                task_type=AITaskType.TREND_PREDICTION,
                prompt=prompt,
                context={'domain': domain, 'metrics': metrics},
                model=AIModelType.GPT_4_TURBO,
                max_tokens=800,
                temperature=0.4
            )
        )
    
    def generate_investment_advice(self, portfolio_data: List[Dict[str, Any]], 
                                 investment_goals: Dict[str, Any]) -> Dict[str, Any]:
        """Generate personalized investment advice using AI."""
        portfolio_summary = self._prepare_comprehensive_portfolio_summary(portfolio_data)
        goals_summary = self._prepare_goals_summary(investment_goals)
        
        prompt = f"""
        Provide personalized domain investment advice based on:
        
        Current Portfolio:
        {portfolio_summary}
        
        Investment Goals:
        {goals_summary}
        
        Generate advice on:
        1. Portfolio diversification recommendations
        2. Risk management strategies
        3. Optimal allocation by niche/business model
        4. Domains to consider selling
        5. New investment opportunities
        6. Timeline for achieving goals
        7. Performance optimization strategies
        
        Provide specific, actionable recommendations with reasoning.
        Format as JSON with detailed advice for each section.
        """
        
        return self._make_ai_request(
            AIRequest(
                task_type=AITaskType.INVESTMENT_ADVICE,
                prompt=prompt,
                context={'portfolio': portfolio_data, 'goals': investment_goals},
                model=AIModelType.GPT_4_TURBO,
                max_tokens=1200,
                temperature=0.5
            )
        )
    
    def _prepare_portfolio_summary(self, portfolio_data: List[Dict[str, Any]], niche: str) -> str:
        """Prepare portfolio summary for AI analysis."""
        niche_domains = [d for d in portfolio_data if d.get('niche', '').lower() == niche.lower()]
        
        if not niche_domains:
            return f"No domains found in {niche} niche."
        
        total_investment = sum(d.get('purchase_price', 0) for d in niche_domains)
        total_revenue = sum(d.get('revenue_generated', 0) for d in niche_domains)
        avg_roi = ((total_revenue - total_investment) / total_investment * 100) if total_investment > 0 else 0
        
        summary = f"""
        {niche} Niche Portfolio Summary:
        - Total domains: {len(niche_domains)}
        - Total investment: ${total_investment:,.2f}
        - Total revenue: ${total_revenue:,.2f}
        - Average ROI: {avg_roi:.1f}%
        - Active domains: {len([d for d in niche_domains if d.get('status') == 'active'])}
        - Sold domains: {len([d for d in niche_domains if d.get('status') == 'sold'])}
        """
        
        return summary
    
    def _prepare_comprehensive_portfolio_summary(self, portfolio_data: List[Dict[str, Any]]) -> str:
        """Prepare comprehensive portfolio summary."""
        if not portfolio_data:
            return "Empty portfolio."
        
        total_domains = len(portfolio_data)
        total_investment = sum(d.get('purchase_price', 0) for d in portfolio_data)
        total_revenue = sum(d.get('revenue_generated', 0) for d in portfolio_data)
        
        # Group by niche
        niches = {}
        for domain in portfolio_data:
            niche = domain.get('niche', 'Unknown')
            if niche not in niches:
                niches[niche] = {'count': 0, 'investment': 0, 'revenue': 0}
            niches[niche]['count'] += 1
            niches[niche]['investment'] += domain.get('purchase_price', 0)
            niches[niche]['revenue'] += domain.get('revenue_generated', 0)
        
        summary = f"""
        Portfolio Overview:
        - Total domains: {total_domains}
        - Total investment: ${total_investment:,.2f}
        - Total revenue: ${total_revenue:,.2f}
        - Overall ROI: {((total_revenue - total_investment) / total_investment * 100) if total_investment > 0 else 0:.1f}%
        
        Niche Breakdown:
        """
        
        for niche, data in niches.items():
            roi = ((data['revenue'] - data['investment']) / data['investment'] * 100) if data['investment'] > 0 else 0
            summary += f"- {niche}: {data['count']} domains, ${data['investment']:,.2f} invested, {roi:.1f}% ROI\n"
        
        return summary
    
    def _prepare_goals_summary(self, goals: Dict[str, Any]) -> str:
        """Prepare investment goals summary."""
        return f"""
        Investment Goals:
        - Target ROI: {goals.get('target_roi', 'Not specified')}%
        - Investment timeline: {goals.get('timeline', 'Not specified')}
        - Risk tolerance: {goals.get('risk_tolerance', 'Not specified')}
        - Budget: ${goals.get('budget', 'Not specified')}
        - Preferred niches: {', '.join(goals.get('preferred_niches', ['Not specified']))}
        """
    
    def _make_ai_request(self, request: AIRequest) -> Dict[str, Any]:
        """Make AI request and return structured response."""
        if not self.client:
            return {
                'success': False,
                'error': 'OpenAI client not available',
                'content': 'AI features require OpenAI API key'
            }
        
        start_time = time.time()
        request_id = request.request_id or f"ai_{int(time.time())}"
        
        try:
            response = self.client.chat.completions.create(
                model=request.model.value,
                messages=[
                    {"role": "system", "content": "You are an expert domain investment analyst with deep knowledge of digital assets, SEO, and online business models. Provide detailed, actionable insights based on data and market trends."},
                    {"role": "user", "content": request.prompt}
                ],
                max_tokens=request.max_tokens,
                temperature=request.temperature
            )
            
            processing_time = time.time() - start_time
            content = response.choices[0].message.content
            tokens_used = response.usage.total_tokens
            
            # Try to parse JSON response
            try:
                parsed_content = json.loads(content)
                content = parsed_content
            except json.JSONDecodeError:
                # Keep as string if not valid JSON
                pass
            
            ai_response = AIResponse(
                request_id=request_id,
                task_type=request.task_type,
                content=content,
                confidence_score=0.8,  # Default confidence
                processing_time=processing_time,
                tokens_used=tokens_used,
                model_used=request.model,
                timestamp=datetime.utcnow(),
                metadata={'request_context': request.context}
            )
            
            self.logger.info(f"AI request completed: {request.task_type.value} in {processing_time:.2f}s")
            
            return {
                'success': True,
                'response': ai_response.to_dict(),
                'content': content
            }
            
        except Exception as e:
            self.logger.error(f"AI request failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'content': f'AI request failed: {str(e)}'
            }

class AIManager:
    """Central manager for all AI features."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.api_key = self.config.get('openai_api_key')
        
        # Initialize AI components
        self.content_generator = AIContentGenerator(self.api_key)
        self.market_analyst = AIMarketAnalyst(self.api_key)
        
        self.logger = logging.getLogger('ai.manager')
        self.request_history = []
        self.usage_stats = {
            'total_requests': 0,
            'total_tokens': 0,
            'requests_by_type': {},
            'average_response_time': 0
        }
    
    def is_available(self) -> bool:
        """Check if AI features are available."""
        return OPENAI_AVAILABLE and self.api_key is not None
    
    def generate_domain_content(self, domain: str, niche: str, business_model: str) -> Dict[str, Any]:
        """Generate comprehensive content for a domain."""
        if not self.is_available():
            return {'success': False, 'error': 'AI features not available'}
        
        try:
            # Generate description
            description_result = self.content_generator.generate_domain_description(domain, niche, business_model)
            
            # Generate SEO content
            seo_keywords = [domain.split('.')[0], niche, business_model, 'investment', 'premium domain']
            seo_result = self.content_generator.generate_seo_content(domain, niche, seo_keywords)
            
            self._update_usage_stats('content_generation', 2)
            
            return {
                'success': True,
                'description': description_result.get('content', {}),
                'seo_content': seo_result.get('content', {}),
                'generated_at': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Content generation failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def analyze_investment_opportunity(self, domain: str, metrics: Dict[str, Any], 
                                     portfolio_context: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Comprehensive AI analysis of investment opportunity."""
        if not self.is_available():
            return {'success': False, 'error': 'AI features not available'}
        
        try:
            # Predict performance
            performance_result = self.market_analyst.predict_domain_performance(domain, metrics)
            
            # Analyze market trends if portfolio context provided
            market_analysis = None
            if portfolio_context and metrics.get('niche'):
                market_result = self.market_analyst.analyze_market_trends(metrics['niche'], portfolio_context)
                market_analysis = market_result.get('content', {})
            
            self._update_usage_stats('investment_analysis', 1 + (1 if market_analysis else 0))
            
            return {
                'success': True,
                'performance_prediction': performance_result.get('content', {}),
                'market_analysis': market_analysis,
                'analyzed_at': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Investment analysis failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_portfolio_advice(self, portfolio_data: List[Dict[str, Any]], 
                           investment_goals: Dict[str, Any]) -> Dict[str, Any]:
        """Get AI-powered portfolio advice."""
        if not self.is_available():
            return {'success': False, 'error': 'AI features not available'}
        
        try:
            advice_result = self.market_analyst.generate_investment_advice(portfolio_data, investment_goals)
            
            self._update_usage_stats('portfolio_advice', 1)
            
            return {
                'success': True,
                'advice': advice_result.get('content', {}),
                'generated_at': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Portfolio advice generation failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def _update_usage_stats(self, request_type: str, request_count: int):
        """Update usage statistics."""
        self.usage_stats['total_requests'] += request_count
        
        if request_type not in self.usage_stats['requests_by_type']:
            self.usage_stats['requests_by_type'][request_type] = 0
        self.usage_stats['requests_by_type'][request_type] += request_count
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Get AI usage statistics."""
        return {
            'ai_available': self.is_available(),
            'usage_stats': self.usage_stats,
            'request_history_count': len(self.request_history)
        }

# Global AI manager instance
ai_manager = AIManager()
