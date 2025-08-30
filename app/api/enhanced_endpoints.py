# app/api/enhanced_endpoints.py
"""
Enhanced API endpoints for domain reseller application.
Provides comprehensive REST API access to all enhanced features.
"""

from flask import Blueprint, request, jsonify, g
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import logging
import uuid

# Import enhanced modules
from ..core.analytics import AdvancedAnalytics
from ..core.reporting import ReportGenerator
from ..core.security import SecurityManager, require_api_key, require_permission
from ..core.realtime import realtime_manager, NotificationType
from ..core.performance import cache_manager, job_processor, cache_result
from ..core.ml_features import ml_manager
from ..core.error_handling import (
    ValidationError, BusinessLogicError, InputValidator,
    validate_domain_investment_data, ErrorHandler
)
from ..core.agents import (
    IntelligentSourcingAgent, SmartContentAgent,
    RiskAssessmentAgent, AutomatedMarketingAgent
)

# Create blueprint
api_bp = Blueprint('enhanced_api', __name__, url_prefix='/api/v2')

# Initialize components
analytics = AdvancedAnalytics()
report_generator = ReportGenerator()
security_manager = SecurityManager()
error_handler = ErrorHandler()
validator = InputValidator()
logger = logging.getLogger('api.enhanced')

@api_bp.errorhandler(ValidationError)
def handle_validation_error(error):
    """Handle validation errors."""
    return error_handler.handle_error(error), 400

@api_bp.errorhandler(BusinessLogicError)
def handle_business_logic_error(error):
    """Handle business logic errors."""
    return error_handler.handle_error(error), 422

@api_bp.errorhandler(Exception)
def handle_unexpected_error(error):
    """Handle unexpected errors."""
    return error_handler.handle_error(error), 500

# Portfolio Analytics Endpoints
@api_bp.route('/analytics/portfolio', methods=['POST'])
@require_api_key('analytics:read')
def analyze_portfolio():
    """Analyze portfolio performance."""
    try:
        data = request.get_json()
        domains_data = data.get('domains', [])
        
        if not domains_data:
            raise ValidationError("No domain data provided")
        
        # Validate domain data
        for domain in domains_data:
            validate_domain_investment_data(domain)
        
        # Perform analysis
        portfolio_metrics = analytics.analyze_portfolio_performance(domains_data)
        risk_analysis = analytics.analyze_risk_distribution(domains_data)
        market_trends = analytics.analyze_market_trends(domains_data)
        
        return jsonify({
            'success': True,
            'data': {
                'portfolio_metrics': portfolio_metrics.__dict__,
                'risk_analysis': risk_analysis,
                'market_trends': [trend.__dict__ for trend in market_trends],
                'analysis_date': datetime.utcnow().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"Portfolio analysis error: {e}")
        raise

@api_bp.route('/analytics/domain/<domain_id>', methods=['POST'])
@require_api_key('analytics:read')
def analyze_domain_performance(domain_id):
    """Analyze individual domain performance."""
    try:
        data = request.get_json()
        domain_data = data.get('domain_data', {})
        
        if not domain_data:
            raise ValidationError("No domain data provided")
        
        # Validate domain data
        validate_domain_investment_data(domain_data)
        
        # Perform analysis
        performance = analytics.analyze_domain_performance(domain_data)
        
        # Generate ROI projections
        projections = analytics.generate_roi_projections(domain_data)
        
        return jsonify({
            'success': True,
            'data': {
                'performance': performance.__dict__,
                'roi_projections': projections,
                'analysis_date': datetime.utcnow().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"Domain analysis error: {e}")
        raise

# Reporting Endpoints
@api_bp.route('/reports/executive-summary', methods=['POST'])
@require_api_key('reports:read')
@cache_result(ttl_seconds=1800)  # Cache for 30 minutes
def generate_executive_summary():
    """Generate executive summary report."""
    try:
        data = request.get_json()
        domains_data = data.get('domains', [])
        
        if not domains_data:
            raise ValidationError("No domain data provided")
        
        # Generate report
        summary = report_generator.generate_executive_summary(domains_data)
        
        return jsonify({
            'success': True,
            'data': summary
        })
        
    except Exception as e:
        logger.error(f"Executive summary error: {e}")
        raise

@api_bp.route('/reports/detailed-analytics', methods=['POST'])
@require_api_key('reports:read')
def generate_detailed_report():
    """Generate detailed analytics report."""
    try:
        data = request.get_json()
        domains_data = data.get('domains', [])
        
        if not domains_data:
            raise ValidationError("No domain data provided")
        
        # Generate report
        detailed_report = report_generator.generate_detailed_analytics_report(domains_data)
        
        return jsonify({
            'success': True,
            'data': detailed_report
        })
        
    except Exception as e:
        logger.error(f"Detailed report error: {e}")
        raise

# Enhanced Agent Endpoints
@api_bp.route('/agents/sourcing/discover', methods=['POST'])
@require_api_key('agents:use')
def discover_domains():
    """Discover domains using enhanced sourcing agent."""
    try:
        data = request.get_json()
        niche = data.get('niche')
        max_price = data.get('max_price', 1000)
        
        if not niche:
            raise ValidationError("Niche is required")
        
        validator.validate_niche(niche)
        validator.validate_price(max_price, 'max_price')
        
        # Initialize agent
        config = {'enable_scraping': False}  # Safe default
        agent = IntelligentSourcingAgent(config)
        
        # Discover domains
        domains = agent._scrape_expired_domains(niche, max_price)
        
        return jsonify({
            'success': True,
            'data': {
                'domains': domains,
                'search_criteria': {
                    'niche': niche,
                    'max_price': max_price
                },
                'discovered_at': datetime.utcnow().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"Domain discovery error: {e}")
        raise

@api_bp.route('/agents/content/generate', methods=['POST'])
@require_api_key('agents:use')
def generate_content():
    """Generate content using enhanced content agent."""
    try:
        data = request.get_json()
        domain = data.get('domain')
        niche = data.get('niche')
        business_model = data.get('business_model')
        
        if not all([domain, niche, business_model]):
            raise ValidationError("Domain, niche, and business_model are required")
        
        validator.validate_domain(domain)
        validator.validate_niche(niche)
        validator.validate_business_model(business_model)
        
        # Initialize agent
        agent = SmartContentAgent({})
        
        # Generate content
        content = agent.generate_content(domain, niche, business_model)
        
        return jsonify({
            'success': True,
            'data': {
                'content': content,
                'generated_at': datetime.utcnow().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"Content generation error: {e}")
        raise

@api_bp.route('/agents/risk/assess', methods=['POST'])
@require_api_key('agents:use')
def assess_risk():
    """Assess domain risk using enhanced risk agent."""
    try:
        data = request.get_json()
        domain = data.get('domain')
        metrics = data.get('metrics', {})
        
        if not domain:
            raise ValidationError("Domain is required")
        
        validator.validate_domain(domain)
        
        # Validate metrics
        if 'price' in metrics:
            validator.validate_price(metrics['price'])
        
        # Initialize agent
        agent = RiskAssessmentAgent({})
        
        # Assess risk
        risk_assessment = agent.assess_domain_risks(domain, metrics)
        
        return jsonify({
            'success': True,
            'data': {
                'risk_assessment': risk_assessment,
                'assessed_at': datetime.utcnow().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"Risk assessment error: {e}")
        raise

@api_bp.route('/agents/marketing/listing', methods=['POST'])
@require_api_key('agents:use')
def create_marketing_listing():
    """Create marketing listing using enhanced marketing agent."""
    try:
        data = request.get_json()
        domain = data.get('domain')
        valuation = data.get('valuation', {})
        content = data.get('content', {})
        
        if not domain:
            raise ValidationError("Domain is required")
        
        validator.validate_domain(domain)
        
        # Initialize agent
        agent = AutomatedMarketingAgent({})
        
        # Create listing
        listing = agent.create_flippa_listing(domain, valuation, content)
        
        return jsonify({
            'success': True,
            'data': {
                'listing': listing,
                'created_at': datetime.utcnow().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"Marketing listing error: {e}")
        raise

# Machine Learning Endpoints
@api_bp.route('/ml/predict/valuation', methods=['POST'])
@require_api_key('ml:use')
def predict_domain_valuation():
    """Predict domain valuation using ML model."""
    try:
        data = request.get_json()
        domain_data = data.get('domain_data', {})
        
        if not domain_data:
            raise ValidationError("Domain data is required")
        
        # Validate domain data
        if 'domain' in domain_data:
            validator.validate_domain(domain_data['domain'])
        
        # Make prediction
        prediction = ml_manager.predict_domain_value(domain_data)
        
        if prediction is None:
            return jsonify({
                'success': False,
                'error': 'ML model not available or not trained'
            }), 503
        
        return jsonify({
            'success': True,
            'data': {
                'prediction': prediction.to_dict(),
                'predicted_at': datetime.utcnow().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"ML prediction error: {e}")
        raise

@api_bp.route('/ml/models/status', methods=['GET'])
@require_api_key('ml:read')
def get_ml_model_status():
    """Get ML model status and metrics."""
    try:
        from ..core.ml_features import ModelType
        
        status = {
            'ml_available': ml_manager.is_ml_available(),
            'models': {}
        }
        
        # Get metrics for each model type
        for model_type in ModelType:
            metrics = ml_manager.get_model_metrics(model_type)
            if metrics:
                status['models'][model_type.value] = metrics.to_dict()
        
        return jsonify({
            'success': True,
            'data': status
        })
        
    except Exception as e:
        logger.error(f"ML status error: {e}")
        raise

# Real-time Features Endpoints
@api_bp.route('/realtime/notifications', methods=['POST'])
@require_api_key('realtime:write')
def send_notification():
    """Send real-time notification."""
    try:
        data = request.get_json()
        notification_type = data.get('type')
        title = data.get('title')
        message = data.get('message')
        user_id = data.get('user_id')
        priority = data.get('priority', 'medium')
        
        if not all([notification_type, title, message]):
            raise ValidationError("Type, title, and message are required")
        
        # Create and send notification
        notification = realtime_manager.notification_manager.create_notification(
            NotificationType(notification_type),
            title,
            message,
            data.get('data', {}),
            user_id,
            priority
        )
        
        # Send notification (this would be async in production)
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        success = loop.run_until_complete(
            realtime_manager.notification_manager.send_notification(notification)
        )
        loop.close()
        
        return jsonify({
            'success': success,
            'data': {
                'notification_id': notification.id,
                'sent_at': datetime.utcnow().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"Notification error: {e}")
        raise

@api_bp.route('/realtime/stats', methods=['GET'])
@require_api_key('realtime:read')
def get_realtime_stats():
    """Get real-time system statistics."""
    try:
        stats = realtime_manager.get_realtime_stats()
        
        return jsonify({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        logger.error(f"Realtime stats error: {e}")
        raise

# Performance and Caching Endpoints
@api_bp.route('/performance/cache/stats', methods=['GET'])
@require_api_key('admin:read')
def get_cache_stats():
    """Get cache performance statistics."""
    try:
        stats = cache_manager.get_stats()
        
        return jsonify({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        logger.error(f"Cache stats error: {e}")
        raise

@api_bp.route('/performance/cache/clear', methods=['POST'])
@require_permission('admin:write')
def clear_cache():
    """Clear cache entries."""
    try:
        data = request.get_json() or {}
        pattern = data.get('pattern')
        
        cache_manager.clear(pattern)
        
        return jsonify({
            'success': True,
            'data': {
                'cleared_at': datetime.utcnow().isoformat(),
                'pattern': pattern
            }
        })
        
    except Exception as e:
        logger.error(f"Cache clear error: {e}")
        raise

@api_bp.route('/performance/jobs/stats', methods=['GET'])
@require_api_key('admin:read')
def get_job_stats():
    """Get background job statistics."""
    try:
        stats = job_processor.get_stats()
        
        return jsonify({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        logger.error(f"Job stats error: {e}")
        raise

# Security and API Management Endpoints
@api_bp.route('/security/api-keys', methods=['POST'])
@require_permission('admin:write')
def create_api_key():
    """Create new API key."""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        name = data.get('name')
        permissions = data.get('permissions', [])
        expires_days = data.get('expires_days')
        rate_limit = data.get('rate_limit', 1000)
        
        if not all([user_id, name]):
            raise ValidationError("User ID and name are required")
        
        # Generate API key
        api_key, api_key_data = security_manager.generate_api_key(
            user_id, name, permissions, expires_days, rate_limit
        )
        
        return jsonify({
            'success': True,
            'data': {
                'api_key': api_key,
                'key_info': {
                    'key_id': api_key_data.key_id,
                    'name': api_key_data.name,
                    'permissions': api_key_data.permissions,
                    'rate_limit': api_key_data.rate_limit,
                    'expires_at': api_key_data.expires_at.isoformat() if api_key_data.expires_at else None
                }
            }
        })
        
    except Exception as e:
        logger.error(f"API key creation error: {e}")
        raise

# Health Check Endpoint
@api_bp.route('/health', methods=['GET'])
def health_check():
    """Comprehensive health check."""
    try:
        health_status = {
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'version': '2.0.0',
            'components': {
                'analytics': True,
                'reporting': True,
                'ml_features': ml_manager.is_ml_available(),
                'realtime': realtime_manager.is_running,
                'cache': cache_manager.memory_cache is not None,
                'security': True
            }
        }
        
        # Check if any critical components are down
        critical_components = ['analytics', 'reporting', 'security']
        if not all(health_status['components'][comp] for comp in critical_components):
            health_status['status'] = 'degraded'
        
        status_code = 200 if health_status['status'] == 'healthy' else 503
        
        return jsonify({
            'success': True,
            'data': health_status
        }), status_code
        
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return jsonify({
            'success': False,
            'error': 'Health check failed',
            'timestamp': datetime.utcnow().isoformat()
        }), 500
