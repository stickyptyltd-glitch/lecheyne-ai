# tests/test_all_enhanced_features.py
"""
Comprehensive test suite for all enhanced features.
Tests AI, mobile UI, blockchain, visualization, automation, social, and monitoring features.
"""

import pytest
import unittest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
import json
import time
import threading

# Import all enhanced modules
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.core.ai_features import AIManager, AITaskType, AIModelType
from app.ui.components.mobile_components import MobileCard, MobileButton, MobileList, MobileModal
from app.core.blockchain import BlockchainManager, CryptocurrencyType, BlockchainNetwork
from app.ui.visualization import PortfolioVisualization, DashboardBuilder
from app.core.automation import AutomationEngine, AutomatedTrader, PortfolioRebalancer
from app.core.social import SocialManager, CommunityType, InvestmentType
from app.core.monitoring import MonitoringManager, AlertSeverity, MetricType, AlertCondition

class TestAIFeatures(unittest.TestCase):
    """Test AI and machine learning features."""
    
    def setUp(self):
        self.ai_manager = AIManager()
    
    def test_ai_availability_check(self):
        """Test AI availability checking."""
        is_available = self.ai_manager.is_available()
        self.assertIsInstance(is_available, bool)
    
    def test_ai_content_generation_structure(self):
        """Test AI content generation structure (without API key)."""
        result = self.ai_manager.generate_domain_content(
            domain="techsolutions.com",
            niche="technology",
            business_model="affiliate"
        )
        
        self.assertIsInstance(result, dict)
        self.assertIn('success', result)
        
        # Without API key, should return error
        if not self.ai_manager.is_available():
            self.assertFalse(result['success'])
            self.assertIn('error', result)
    
    def test_ai_investment_analysis_structure(self):
        """Test AI investment analysis structure."""
        metrics = {
            'domain': 'example.com',
            'dr': 25,
            'da': 30,
            'niche': 'technology',
            'price': 500
        }
        
        result = self.ai_manager.analyze_investment_opportunity(
            domain="example.com",
            metrics=metrics
        )
        
        self.assertIsInstance(result, dict)
        self.assertIn('success', result)
    
    def test_ai_usage_stats(self):
        """Test AI usage statistics."""
        stats = self.ai_manager.get_usage_stats()
        
        self.assertIsInstance(stats, dict)
        self.assertIn('ai_available', stats)
        self.assertIn('usage_stats', stats)

class TestMobileUIComponents(unittest.TestCase):
    """Test mobile UI components."""
    
    def test_mobile_card_rendering(self):
        """Test mobile card component rendering."""
        html = MobileCard.render(
            title="Test Card",
            content="This is test content",
            actions=[{
                'label': 'Click Me',
                'variant': 'primary',
                'onclick': 'alert("clicked")'
            }]
        )
        
        self.assertIsInstance(html, str)
        self.assertIn('Test Card', html)
        self.assertIn('This is test content', html)
        self.assertIn('Click Me', html)
        self.assertIn('mobile-card', html)
    
    def test_mobile_button_rendering(self):
        """Test mobile button component rendering."""
        from app.ui.components.mobile_components import ComponentVariant, ComponentSize
        
        html = MobileButton.render(
            label="Test Button",
            variant=ComponentVariant.PRIMARY,
            size=ComponentSize.MEDIUM,
            onclick="testFunction()"
        )
        
        self.assertIsInstance(html, str)
        self.assertIn('Test Button', html)
        self.assertIn('btn--primary', html)
        self.assertIn('btn--md', html)
        self.assertIn('testFunction()', html)
    
    def test_mobile_list_rendering(self):
        """Test mobile list component rendering."""
        items = [
            {
                'title': 'Item 1',
                'subtitle': 'Subtitle 1',
                'description': 'Description 1'
            },
            {
                'title': 'Item 2',
                'subtitle': 'Subtitle 2',
                'description': 'Description 2'
            }
        ]
        
        html = MobileList.render(items=items)
        
        self.assertIsInstance(html, str)
        self.assertIn('Item 1', html)
        self.assertIn('Item 2', html)
        self.assertIn('mobile-list', html)
    
    def test_mobile_modal_rendering(self):
        """Test mobile modal component rendering."""
        html = MobileModal.render(
            title="Test Modal",
            content="<p>Modal content</p>",
            modal_id="test-modal",
            actions=[{
                'label': 'Close',
                'variant': 'secondary',
                'onclick': 'closeModal("test-modal")'
            }]
        )
        
        self.assertIsInstance(html, str)
        self.assertIn('Test Modal', html)
        self.assertIn('Modal content', html)
        self.assertIn('test-modal', html)
        self.assertIn('mobile-modal', html)

class TestBlockchainFeatures(unittest.TestCase):
    """Test blockchain integration features."""
    
    def setUp(self):
        self.blockchain_manager = BlockchainManager()
    
    def test_blockchain_availability(self):
        """Test blockchain availability check."""
        is_available = self.blockchain_manager.is_available()
        self.assertIsInstance(is_available, bool)
    
    def test_supported_networks(self):
        """Test supported networks listing."""
        networks = self.blockchain_manager.get_supported_networks()
        self.assertIsInstance(networks, list)
    
    def test_supported_currencies(self):
        """Test supported currencies listing."""
        currencies = self.blockchain_manager.get_supported_currencies()
        self.assertIsInstance(currencies, list)
        self.assertIn('ETH', currencies)
        self.assertIn('BTC', currencies)
    
    def test_domain_tokenization_structure(self):
        """Test domain tokenization structure."""
        valuation = {'predicted_price': 1000, 'dr': 25, 'niche_tag': 'technology'}
        analytics = {'risk_level': 'LOW', 'roi_potential': 15.5}
        
        result = self.blockchain_manager.tokenize_domain(
            domain="example.com",
            owner_address="0x1234567890123456789012345678901234567890",
            valuation=valuation,
            analytics=analytics
        )
        
        self.assertIsInstance(result, dict)
        self.assertIn('success', result)
    
    def test_crypto_payment_creation(self):
        """Test cryptocurrency payment creation."""
        result = self.blockchain_manager.create_crypto_payment(
            amount=100.0,
            currency="ETH",
            network="ethereum"
        )
        
        self.assertIsInstance(result, dict)
        # Should work even without Web3 (mock implementation)
        if result.get('success'):
            self.assertIn('payment_id', result)
    
    def test_blockchain_stats(self):
        """Test blockchain statistics."""
        stats = self.blockchain_manager.get_blockchain_stats()
        
        self.assertIsInstance(stats, dict)
        self.assertIn('blockchain_available', stats)
        self.assertIn('supported_networks', stats)
        self.assertIn('supported_currencies', stats)

class TestVisualizationFeatures(unittest.TestCase):
    """Test data visualization features."""
    
    def setUp(self):
        self.portfolio_viz = PortfolioVisualization()
        self.dashboard_builder = DashboardBuilder()
        
        # Sample portfolio data
        self.sample_portfolio = [
            {
                'domain': 'tech1.com',
                'purchase_price': 200,
                'revenue_generated': 350,
                'purchase_date': '2023-01-01T00:00:00',
                'status': 'sold',
                'niche': 'technology',
                'risk_level': 'LOW'
            },
            {
                'domain': 'biz2.com',
                'purchase_price': 150,
                'revenue_generated': 180,
                'purchase_date': '2023-02-01T00:00:00',
                'status': 'active',
                'niche': 'business',
                'risk_level': 'MEDIUM'
            }
        ]
    
    def test_portfolio_overview_chart(self):
        """Test portfolio overview chart generation."""
        chart_html = self.portfolio_viz.create_portfolio_overview_chart(self.sample_portfolio)
        
        self.assertIsInstance(chart_html, str)
        self.assertIn('Portfolio Overview', chart_html)
        self.assertIn('chart-container', chart_html)
        self.assertIn('Chart.js', chart_html)
    
    def test_roi_trend_chart(self):
        """Test ROI trend chart generation."""
        chart_html = self.portfolio_viz.create_roi_trend_chart(self.sample_portfolio)
        
        self.assertIsInstance(chart_html, str)
        self.assertIn('ROI Trend', chart_html)
        self.assertIn('chart-container', chart_html)
    
    def test_niche_distribution_chart(self):
        """Test niche distribution chart generation."""
        chart_html = self.portfolio_viz.create_niche_distribution_chart(self.sample_portfolio)
        
        self.assertIsInstance(chart_html, str)
        self.assertIn('Niche', chart_html)
        self.assertIn('chart-container', chart_html)
    
    def test_executive_dashboard(self):
        """Test executive dashboard generation."""
        dashboard_html = self.dashboard_builder.create_executive_dashboard(
            self.sample_portfolio, {}
        )
        
        self.assertIsInstance(dashboard_html, str)
        self.assertIn('Executive Dashboard', dashboard_html)
        self.assertIn('metrics-grid', dashboard_html)
        self.assertIn('charts-grid', dashboard_html)

class TestAutomationFeatures(unittest.TestCase):
    """Test automation features."""
    
    def setUp(self):
        self.automation_engine = AutomationEngine()
        self.trader = AutomatedTrader()
        self.rebalancer = PortfolioRebalancer()
    
    def test_automated_trading_buy_order(self):
        """Test automated buy order creation."""
        result = self.trader.create_buy_order(
            domain="example.com",
            max_price=500.0,
            conditions={'max_attempts': 3}
        )
        
        self.assertIsInstance(result, dict)
        self.assertTrue(result['success'])
        self.assertIn('order_id', result)
    
    def test_automated_trading_sell_order(self):
        """Test automated sell order creation."""
        result = self.trader.create_sell_order(
            domain="example.com",
            min_price=800.0,
            conditions={'max_attempts': 5}
        )
        
        self.assertIsInstance(result, dict)
        self.assertTrue(result['success'])
        self.assertIn('order_id', result)
    
    def test_portfolio_balance_analysis(self):
        """Test portfolio balance analysis."""
        portfolio_data = [
            {'niche': 'technology', 'current_value': 1000},
            {'niche': 'technology', 'current_value': 1500},
            {'niche': 'business', 'current_value': 500}
        ]
        
        analysis = self.rebalancer.analyze_portfolio_balance(portfolio_data)
        
        self.assertIsInstance(analysis, dict)
        self.assertIn('balanced', analysis)
        self.assertIn('niche_distribution', analysis)
        self.assertIn('recommendations', analysis)
    
    def test_automation_engine_stats(self):
        """Test automation engine statistics."""
        stats = self.automation_engine.get_automation_stats()
        
        self.assertIsInstance(stats, dict)
        self.assertIn('engine_running', stats)
        self.assertIn('total_rules', stats)
        self.assertIn('active_trades', stats)

class TestSocialFeatures(unittest.TestCase):
    """Test social and collaboration features."""
    
    def setUp(self):
        self.social_manager = SocialManager()
    
    def test_user_profile_creation(self):
        """Test user profile creation."""
        result = self.social_manager.create_user_profile(
            user_id="user123",
            username="testuser",
            email="test@example.com",
            display_name="Test User",
            bio="Test bio"
        )
        
        self.assertIsInstance(result, dict)
        self.assertTrue(result['success'])
        self.assertIn('user', result)
    
    def test_community_creation(self):
        """Test community creation."""
        result = self.social_manager.community_manager.create_community(
            name="Test Community",
            description="A test community",
            owner_id="user123",
            community_type=CommunityType.PUBLIC
        )
        
        self.assertIsInstance(result, dict)
        self.assertTrue(result['success'])
        self.assertIn('community', result)
    
    def test_investment_opportunity_creation(self):
        """Test collaborative investment creation."""
        result = self.social_manager.investment_manager.create_investment_opportunity(
            name="Test Investment",
            description="Test investment opportunity",
            domain="example.com",
            target_amount=5000.0,
            organizer_id="user123",
            investment_type=InvestmentType.SYNDICATE
        )
        
        self.assertIsInstance(result, dict)
        self.assertTrue(result['success'])
        self.assertIn('investment', result)
    
    def test_social_stats(self):
        """Test social platform statistics."""
        stats = self.social_manager.get_social_stats()
        
        self.assertIsInstance(stats, dict)
        self.assertIn('total_users', stats)
        self.assertIn('total_communities', stats)
        self.assertIn('total_investments', stats)

class TestMonitoringFeatures(unittest.TestCase):
    """Test monitoring and alerting features."""
    
    def setUp(self):
        self.monitoring_manager = MonitoringManager()
    
    def test_monitoring_dashboard(self):
        """Test monitoring dashboard data."""
        dashboard_data = self.monitoring_manager.get_monitoring_dashboard()
        
        self.assertIsInstance(dashboard_data, dict)
        self.assertIn('system_metrics', dashboard_data)
        self.assertIn('application_health', dashboard_data)
        self.assertIn('active_alerts', dashboard_data)
        self.assertIn('monitoring_status', dashboard_data)
    
    def test_alert_creation(self):
        """Test alert creation."""
        alert_id = self.monitoring_manager.alert_manager.create_alert(
            name="Test Alert",
            description="Test alert description",
            metric_type=MetricType.CPU_USAGE,
            condition=AlertCondition.GREATER_THAN,
            threshold=80.0,
            severity=AlertSeverity.WARNING
        )
        
        self.assertIsInstance(alert_id, str)
        self.assertTrue(alert_id.startswith('alert_'))
    
    def test_application_health_check(self):
        """Test application health checking."""
        health = self.monitoring_manager.app_monitor.get_application_health()
        
        self.assertIsInstance(health, dict)
        self.assertIn('status', health)
        self.assertIn('checks', health)
        self.assertIn('timestamp', health)
    
    def test_system_metrics_collection(self):
        """Test system metrics collection."""
        # Start monitoring briefly
        self.monitoring_manager.start()
        time.sleep(2)  # Let it collect some metrics
        
        current_metrics = self.monitoring_manager.system_monitor.get_current_metrics()
        self.assertIsInstance(current_metrics, dict)
        
        self.monitoring_manager.stop()

class TestIntegrationScenarios(unittest.TestCase):
    """Test integration scenarios across all enhanced features."""
    
    def test_comprehensive_domain_analysis_workflow(self):
        """Test complete domain analysis workflow with all features."""
        # Sample domain data
        domain_data = {
            'domain': 'techsolutions.com',
            'purchase_price': 500,
            'dr': 25,
            'da': 30,
            'niche': 'technology',
            'business_model': 'affiliate'
        }
        
        # Test AI analysis (structure only)
        ai_manager = AIManager()
        ai_result = ai_manager.analyze_investment_opportunity(
            domain=domain_data['domain'],
            metrics=domain_data
        )
        self.assertIsInstance(ai_result, dict)
        
        # Test blockchain tokenization
        blockchain_manager = BlockchainManager()
        tokenization_result = blockchain_manager.tokenize_domain(
            domain=domain_data['domain'],
            owner_address="0x1234567890123456789012345678901234567890",
            valuation={'predicted_price': 1000},
            analytics={'risk_level': 'LOW'}
        )
        self.assertIsInstance(tokenization_result, dict)
        
        # Test automation setup
        automation_engine = AutomationEngine()
        stats = automation_engine.get_automation_stats()
        self.assertIsInstance(stats, dict)
    
    def test_social_investment_workflow(self):
        """Test social investment workflow."""
        social_manager = SocialManager()
        
        # Create user
        user_result = social_manager.create_user_profile(
            user_id="investor1",
            username="investor1",
            email="investor1@example.com",
            display_name="Investor One"
        )
        self.assertTrue(user_result['success'])
        
        # Create investment opportunity
        investment_result = social_manager.investment_manager.create_investment_opportunity(
            name="Premium Domain Investment",
            description="Investment in premium tech domain",
            domain="premiumtech.com",
            target_amount=10000.0,
            organizer_id="investor1"
        )
        self.assertTrue(investment_result['success'])
        
        # Test contribution
        investment_id = investment_result['investment']['investment_id']
        contribution_result = social_manager.investment_manager.contribute_to_investment(
            investment_id=investment_id,
            user_id="investor1",
            amount=1000.0
        )
        self.assertTrue(contribution_result['success'])
    
    def test_monitoring_and_alerting_workflow(self):
        """Test monitoring and alerting workflow."""
        monitoring_manager = MonitoringManager()
        
        # Start monitoring
        monitoring_manager.start()
        
        # Record some application metrics
        monitoring_manager.app_monitor.record_api_response_time('/api/domains', 150.0)
        monitoring_manager.app_monitor.record_active_users(25)
        monitoring_manager.app_monitor.record_portfolio_metrics(50000.0, 15)
        
        # Get dashboard data
        dashboard = monitoring_manager.get_monitoring_dashboard()
        self.assertIsInstance(dashboard, dict)
        
        # Stop monitoring
        monitoring_manager.stop()

if __name__ == '__main__':
    # Run all tests with verbose output
    unittest.main(verbosity=2)
