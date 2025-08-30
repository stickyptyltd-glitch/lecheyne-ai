# app/ui/agents.py
"""
Flask blueprint for enhanced AI agent functionality.
Provides web interface for automated domain processing pipeline.
"""

from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from datetime import datetime
import json

from ..core.orchestrator import create_orchestrator, WorkflowConfig
from ..core.agents import (
    IntelligentSourcingAgent, 
    SmartContentAgent, 
    RiskAssessmentAgent,
    AutomatedMarketingAgent
)

agents_bp = Blueprint('agents', __name__, url_prefix='/agents')

@agents_bp.route('/')
@login_required
def dashboard():
    """Main agents dashboard."""
    return render_template('agents/dashboard.html')

@agents_bp.route('/pipeline', methods=['GET', 'POST'])
@login_required
def pipeline():
    """Configure and run the full automation pipeline."""
    if request.method == 'GET':
        return render_template('agents/pipeline.html')
    
    try:
        # Extract configuration from form
        config = WorkflowConfig(
            target_niche=request.form.get('niche', 'business'),
            budget=float(request.form.get('budget', 500)),
            min_dr=int(request.form.get('min_dr', 15)),
            max_risk_score=float(request.form.get('max_risk', 0.6)),
            auto_build_sites=request.form.get('auto_build') == 'on',
            auto_create_listings=request.form.get('auto_list') == 'on',
            max_domains_per_batch=int(request.form.get('max_batch', 5))
        )
        
        # Create and run orchestrator
        orchestrator = create_orchestrator(
            niche=config.target_niche,
            budget=config.budget,
            min_dr=config.min_dr,
            max_risk=config.max_risk_score,
            auto_build=config.auto_build_sites,
            auto_list=config.auto_create_listings,
            max_batch=config.max_domains_per_batch
        )
        
        # Run pipeline (this could take a while)
        results = orchestrator.run_full_pipeline()
        
        # Store results in session or database for later retrieval
        session_id = results['session_id']
        
        flash(f'Pipeline completed successfully! Session ID: {session_id}', 'success')
        return redirect(url_for('agents.results', session_id=session_id))
        
    except Exception as e:
        flash(f'Pipeline failed: {str(e)}', 'error')
        return render_template('agents/pipeline.html')

@agents_bp.route('/results/<session_id>')
def results(session_id):
    """Display pipeline results."""
    # In a real implementation, you'd retrieve results from database
    # For now, we'll show a mock results page
    mock_results = {
        'session_id': session_id,
        'status': 'completed',
        'summary': {
            'total_processed': 3,
            'successful': 2,
            'failed': 1,
            'success_rate': 0.67,
            'total_investment': 340.0,
            'projected_revenue': 680.0,
            'projected_roi': 100.0
        },
        'domains_processed': ['techdeals.com', 'healthguide.net'],
        'failed_domains': {'spamydomain.org': ['High spam score']}
    }
    
    return render_template('agents/results.html', results=mock_results)

@agents_bp.route('/api/analyze-domain', methods=['POST'])
def analyze_domain():
    """API endpoint for single domain analysis."""
    try:
        data = request.json
        domain = data.get('domain')
        
        if not domain:
            return jsonify({'error': 'Domain is required'}), 400
        
        # Mock domain data
        mock_metrics = {
            'domain': domain,
            'dr': 25,
            'da': 32,
            'ref_domains': 45,
            'spam_pct': 8.5,
            'price': 150.0
        }
        
        # Initialize agents for analysis
        config = {'min_dr': 15, 'max_risk_score': 0.6}
        risk_agent = RiskAssessmentAgent(config)
        content_agent = SmartContentAgent(config)
        marketing_agent = AutomatedMarketingAgent(config)
        
        # Run analysis
        risk_assessment = risk_agent.assess_domain_risks(domain, mock_metrics)
        
        # Generate content preview
        from ..core.valuation import tag_business_model
        business_model = tag_business_model(domain)
        content_preview = content_agent.generate_site_content(domain, 'business', business_model)
        
        # Create listing preview
        from ..core.valuation import predict_price, sale_probability
        valuation = {
            'predicted_price': predict_price(mock_metrics),
            'sale_probability': sale_probability(mock_metrics),
            'dr': mock_metrics['dr'],
            'da': mock_metrics['da'],
            'niche_tag': business_model
        }
        
        listing_preview = marketing_agent.create_flippa_listing(domain, valuation, {
            'business_model': business_model,
            'niche': 'business'
        })
        
        return jsonify({
            'domain': domain,
            'metrics': mock_metrics,
            'risk_assessment': risk_assessment,
            'content_preview': {
                'title': content_preview.get('title'),
                'tagline': content_preview.get('tagline'),
                'business_model': business_model
            },
            'valuation': valuation,
            'listing_preview': {
                'title': listing_preview.get('title'),
                'asking_price': listing_preview.get('asking_price'),
                'category': listing_preview.get('category')
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@agents_bp.route('/api/source-domains', methods=['POST'])
def source_domains():
    """API endpoint for intelligent domain sourcing."""
    try:
        data = request.json
        niche = data.get('niche', 'business')
        budget = float(data.get('budget', 500))
        
        # Initialize sourcing agent
        config = {'min_dr': 15, 'budget': budget}
        sourcing_agent = IntelligentSourcingAgent(config)
        
        # Find opportunities
        opportunities = sourcing_agent.discover_opportunities(niche, budget)
        
        return jsonify({
            'niche': niche,
            'budget': budget,
            'opportunities_found': len(opportunities),
            'opportunities': opportunities[:10]  # Limit to first 10
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@agents_bp.route('/api/content-generator', methods=['POST'])
def generate_content():
    """API endpoint for AI content generation."""
    try:
        data = request.json
        domain = data.get('domain')
        niche = data.get('niche', 'business')
        business_model = data.get('business_model', 'affiliate')
        
        if not domain:
            return jsonify({'error': 'Domain is required'}), 400
        
        # Initialize content agent
        config = {}
        content_agent = SmartContentAgent(config)
        
        # Generate content
        content = content_agent.generate_site_content(domain, niche, business_model)
        
        return jsonify({
            'domain': domain,
            'niche': niche,
            'business_model': business_model,
            'content': content
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@agents_bp.route('/risk-analyzer')
def risk_analyzer():
    """Dedicated risk analysis interface."""
    return render_template('agents/risk_analyzer.html')

@agents_bp.route('/content-studio')
def content_studio():
    """AI content generation studio."""
    return render_template('agents/content_studio.html')

@agents_bp.route('/sourcing-hub')
def sourcing_hub():
    """Intelligent domain sourcing interface."""
    return render_template('agents/sourcing_hub.html')

@agents_bp.route('/api/pipeline-status/<session_id>')
def pipeline_status(session_id):
    """Get pipeline execution status."""
    # In a real implementation, this would check actual pipeline status
    # For now, return mock status
    return jsonify({
        'session_id': session_id,
        'status': 'completed',
        'progress': 100,
        'current_stage': 'completed',
        'domains_processed': 3,
        'estimated_completion': None
    })

# Template filters for the agents interface
@agents_bp.app_template_filter('risk_color')
def risk_color_filter(risk_level):
    """Convert risk level to color class."""
    color_map = {
        'MINIMAL': 'success',
        'LOW': 'info', 
        'MEDIUM': 'warning',
        'HIGH': 'danger'
    }
    return color_map.get(risk_level, 'secondary')

@agents_bp.app_template_filter('format_currency')
def format_currency_filter(amount):
    """Format amount as currency."""
    return f"${amount:,.2f}" if amount else "$0.00"

@agents_bp.app_template_filter('format_percentage')
def format_percentage_filter(value):
    """Format decimal as percentage."""
    return f"{value * 100:.1f}%" if value else "0.0%"