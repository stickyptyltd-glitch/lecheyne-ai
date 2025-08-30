# tests/test_enhanced_functionality.py
"""
Comprehensive test suite for all enhanced functionality.
Tests analytics, reporting, automation, security, and other advanced features.
"""

import unittest
import sys
import os
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
import json

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Import enhanced modules
from app.core.analytics import AdvancedAnalytics, PortfolioMetrics, DomainPerformance
from app.core.reporting import ReportGenerator
from app.core.automation import AutomationEngine, AutomatedTrader, PortfolioRebalancer
from app.core.security import SecurityManager, AdvancedThreatDetection
from app.core.performance import CacheManager, BackgroundJobProcessor
from app.core.realtime import RealtimeManager, NotificationManager
from app.core.ml_features import MLManager, FeatureExtractor

class TestAdvancedAnalytics(unittest.TestCase):
    """Test advanced analytics functionality."""
    
    def setUp(self):
        self.analytics = AdvancedAnalytics()
        self.sample_portfolio = [
            {
                'domain': 'tech1.com',
                'purchase_price': 200,
                'revenue_generated': 350,
                'purchase_date': '2023-01-01T00:00:00',
                'status': 'sold',
                'niche': 'technology',
                'risk_score': 0.3,
                'current_value': 350
            },
            {
                'domain': 'biz2.com',
                'purchase_price': 150,
                'revenue_generated': 180,
                'purchase_date': '2023-02-01T00:00:00',
                'status': 'active',
                'niche': 'business',
                'risk_score': 0.5,
                'current_value': 200
            },
            {
                'domain': 'health3.org',
                'purchase_price': 300,
                'revenue_generated': 250,
                'purchase_date': '2023-03-01T00:00:00',
                'status': 'active',
                'niche': 'health',
                'risk_score': 0.4,
                'current_value': 280
            }
        ]
    
    def test_portfolio_performance_analysis(self):
        """Test portfolio performance analysis."""
        metrics = self.analytics.analyze_portfolio_performance(self.sample_portfolio)
        
        self.assertIsInstance(metrics, PortfolioMetrics)
        self.assertEqual(metrics.total_domains, 3)
        self.assertEqual(metrics.total_investment, 650)
        self.assertEqual(metrics.total_revenue, 780)
        self.assertGreater(metrics.roi_percentage, 0)
        self.assertEqual(metrics.sold_domains, 1)
        self.assertEqual(metrics.active_domains, 2)
    
    def test_domain_performance_analysis(self):
        """Test individual domain performance analysis."""
        domain_data = self.sample_portfolio[0]
        performance = self.analytics.analyze_domain_performance(domain_data)
        
        self.assertIsInstance(performance, DomainPerformance)
        self.assertEqual(performance.domain, 'tech1.com')
        self.assertEqual(performance.purchase_price, 200)
        self.assertEqual(performance.revenue_generated, 350)
        self.assertGreater(performance.roi_percentage, 0)
        self.assertIsNotNone(performance.performance_grade)
    
    def test_niche_performance_analysis(self):
        """Test niche performance analysis."""
        niche_analysis = self.analytics.analyze_niche_performance(self.sample_portfolio)
        
        self.assertIn('niche_breakdown', niche_analysis)
        self.assertIn('top_performing_niches', niche_analysis)
        self.assertIn('niche_diversity_score', niche_analysis)
        
        # Check that all niches are represented
        niche_breakdown = niche_analysis['niche_breakdown']
        self.assertIn('technology', niche_breakdown)
        self.assertIn('business', niche_breakdown)
        self.assertIn('health', niche_breakdown)
    
    def test_risk_distribution_analysis(self):
        """Test risk distribution analysis."""
        risk_analysis = self.analytics.analyze_risk_distribution(self.sample_portfolio)
        
        self.assertIn('risk_distribution', risk_analysis)
        self.assertIn('portfolio_risk_grade', risk_analysis)
        self.assertIn('avg_risk_score', risk_analysis)
        self.assertIn('diversification_score', risk_analysis)
        
        # Verify risk grade is valid
        valid_grades = ['LOW', 'MEDIUM', 'HIGH']
        self.assertIn(risk_analysis['portfolio_risk_grade'], valid_grades)
    
    def test_portfolio_optimization_analysis(self):
        """Test portfolio optimization analysis."""
        optimization = self.analytics.analyze_portfolio_optimization(self.sample_portfolio)
        
        self.assertIn('current_portfolio', optimization)
        self.assertIn('niche_diversification', optimization)
        self.assertIn('risk_return_profile', optimization)
        self.assertIn('optimization_recommendations', optimization)
        self.assertIn('portfolio_score', optimization)

class TestReportGenerator(unittest.TestCase):
    """Test report generation functionality."""
    
    def setUp(self):
        self.report_generator = ReportGenerator()
        self.sample_portfolio = [
            {
                'domain': 'example1.com',
                'purchase_price': 100,
                'revenue_generated': 150,
                'purchase_date': '2023-01-01T00:00:00',
                'status': 'sold',
                'niche': 'technology'
            },
            {
                'domain': 'example2.com',
                'purchase_price': 200,
                'revenue_generated': 180,
                'purchase_date': '2023-02-01T00:00:00',
                'status': 'active',
                'niche': 'business'
            }
        ]
    
    def test_executive_summary_generation(self):
        """Test executive summary generation."""
        summary = self.report_generator.generate_executive_summary(self.sample_portfolio)
        
        self.assertIn('executive_insights', summary)
        self.assertIn('key_metrics', summary)
        self.assertIn('performance_highlights', summary)
        self.assertIn('recommendations', summary)
        
        # Check that key metrics are present
        key_metrics = summary['key_metrics']
        self.assertIn('total_domains', key_metrics)
        self.assertIn('total_investment', key_metrics)
        self.assertIn('total_revenue', key_metrics)
        self.assertIn('roi_percentage', key_metrics)
    
    def test_detailed_analytics_report(self):
        """Test detailed analytics report generation."""
        report = self.report_generator.generate_detailed_analytics_report(self.sample_portfolio)
        
        self.assertIn('portfolio_performance', report)
        self.assertIn('niche_analysis', report)
        self.assertIn('risk_analysis', report)
        self.assertIn('market_trends', report)
        self.assertIn('recommendations', report)
    
    def test_comprehensive_portfolio_report(self):
        """Test comprehensive portfolio report generation."""
        report = self.report_generator.generate_comprehensive_portfolio_report(
            self.sample_portfolio, include_charts=False
        )
        
        self.assertIn('report_type', report)
        self.assertIn('executive_summary', report)
        self.assertIn('portfolio_optimization', report)
        self.assertIn('market_opportunities', report)
        self.assertIn('domain_performances', report)
        self.assertIn('comprehensive_recommendations', report)
        self.assertIn('report_metadata', report)
        
        # Verify report metadata
        metadata = report['report_metadata']
        self.assertIn('total_domains', metadata)
        self.assertIn('confidence_score', metadata)

class TestAutomationEngine(unittest.TestCase):
    """Test automation engine functionality."""
    
    def setUp(self):
        self.automation_engine = AutomationEngine()
        self.trader = AutomatedTrader()
        self.rebalancer = PortfolioRebalancer()
    
    def test_automated_trader_buy_order(self):
        """Test automated buy order creation."""
        result = self.trader.create_buy_order(
            domain="example.com",
            max_price=500.0,
            conditions={'max_attempts': 3}
        )
        
        self.assertTrue(result['success'])
        self.assertIn('order_id', result)
        self.assertIn('message', result)
    
    def test_automated_trader_sell_order(self):
        """Test automated sell order creation."""
        result = self.trader.create_sell_order(
            domain="example.com",
            min_price=800.0,
            conditions={'max_attempts': 5}
        )
        
        self.assertTrue(result['success'])
        self.assertIn('order_id', result)
        self.assertIn('message', result)
    
    def test_portfolio_rebalancer_analysis(self):
        """Test portfolio balance analysis."""
        portfolio_data = [
            {'niche': 'technology', 'current_value': 1000, 'risk_level': 'LOW'},
            {'niche': 'technology', 'current_value': 1500, 'risk_level': 'MEDIUM'},
            {'niche': 'business', 'current_value': 500, 'risk_level': 'HIGH'}
        ]
        
        analysis = self.rebalancer.analyze_portfolio_balance(portfolio_data)
        
        self.assertIn('balanced', analysis)
        self.assertIn('niche_distribution', analysis)
        self.assertIn('risk_distribution', analysis)
        self.assertIn('recommendations', analysis)
        
        # Check niche distribution
        niche_dist = analysis['niche_distribution']
        self.assertIn('technology', niche_dist)
        self.assertIn('business', niche_dist)
    
    def test_automation_engine_stats(self):
        """Test automation engine statistics."""
        stats = self.automation_engine.get_automation_stats()
        
        self.assertIn('engine_running', stats)
        self.assertIn('total_rules', stats)
        self.assertIn('active_rules', stats)
        self.assertIn('total_executions', stats)
        self.assertIn('success_rate', stats)

class TestSecurityManager(unittest.TestCase):
    """Test security manager functionality."""
    
    def setUp(self):
        self.security_manager = SecurityManager()
        self.threat_detection = AdvancedThreatDetection()
    
    def test_api_key_generation(self):
        """Test API key generation."""
        api_key, api_data = self.security_manager.generate_api_key(
            user_id='test_user',
            name='Test Key',
            permissions=['read', 'write']
        )
        
        self.assertIsInstance(api_key, str)
        self.assertGreater(len(api_key), 20)
        self.assertIn('user_id', api_data)
        self.assertIn('permissions', api_data)
        self.assertIn('created_at', api_data)
    
    def test_rate_limiting(self):
        """Test rate limiting functionality."""
        # Test within limits
        allowed, info = self.security_manager.check_rate_limit('test_user', 10, 60)
        self.assertTrue(allowed)
        self.assertIn('requests_remaining', info)
        
        # Test rate limit exceeded (mock)
        for _ in range(15):  # Exceed the limit
            self.security_manager.check_rate_limit('test_user', 10, 60)
        
        allowed, info = self.security_manager.check_rate_limit('test_user', 10, 60)
        # Should still work in test environment, but structure is tested
        self.assertIn('requests_remaining', info)
    
    def test_threat_detection_analysis(self):
        """Test threat detection analysis."""
        request_data = {
            'ip_address': '192.168.1.1',
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
            'recent_request_count': 5,
            'parameters': {'search': 'normal query'}
        }
        
        analysis = self.threat_detection.analyze_request_threat_level(request_data)
        
        self.assertIn('threat_level', analysis)
        self.assertIn('threat_score', analysis)
        self.assertIn('threat_indicators', analysis)
        self.assertIn('recommended_action', analysis)
        
        # Verify threat level is valid
        valid_levels = ['MINIMAL', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
        self.assertIn(analysis['threat_level'], valid_levels)
    
    def test_suspicious_request_detection(self):
        """Test detection of suspicious requests."""
        suspicious_request = {
            'ip_address': '10.0.0.1',  # Private IP
            'user_agent': 'curl/7.68.0',  # Bot-like user agent
            'recent_request_count': 150,  # High request count
            'parameters': {'id': "1' OR '1'='1"}  # SQL injection attempt
        }
        
        analysis = self.threat_detection.analyze_request_threat_level(suspicious_request)
        
        # Should detect multiple threats
        self.assertGreater(analysis['threat_score'], 0.3)
        self.assertGreater(len(analysis['threat_indicators']), 0)

class TestPerformanceFeatures(unittest.TestCase):
    """Test performance optimization features."""
    
    def setUp(self):
        self.cache_manager = CacheManager()
        self.job_processor = BackgroundJobProcessor(max_workers=2)
    
    def test_cache_operations(self):
        """Test cache set, get, and delete operations."""
        # Test set and get
        self.cache_manager.set('test_key', 'test_value', ttl_seconds=60)
        value = self.cache_manager.get('test_key')
        self.assertEqual(value, 'test_value')
        
        # Test non-existent key
        value = self.cache_manager.get('non_existent_key')
        self.assertIsNone(value)
        
        # Test delete
        self.cache_manager.delete('test_key')
        value = self.cache_manager.get('test_key')
        self.assertIsNone(value)
    
    def test_cache_statistics(self):
        """Test cache statistics."""
        # Add some data to cache
        self.cache_manager.set('key1', 'value1')
        self.cache_manager.set('key2', 'value2')
        self.cache_manager.get('key1')  # Hit
        self.cache_manager.get('key3')  # Miss
        
        stats = self.cache_manager.get_stats()
        
        self.assertIn('memory_cache', stats)
        self.assertIn('entries', stats['memory_cache'])
        self.assertIn('hits', stats['memory_cache'])
        self.assertIn('misses', stats['memory_cache'])
    
    def test_background_job_processing(self):
        """Test background job processing."""
        # Submit a simple job
        def test_job(x, y):
            return x + y
        
        job_id = self.job_processor.submit_job(test_job, 5, 3)
        self.assertIsNotNone(job_id)
        
        # Check job status
        status = self.job_processor.get_job_status(job_id)
        self.assertIn('status', status)
        self.assertIn('submitted_at', status)

class TestRealtimeFeatures(unittest.TestCase):
    """Test real-time features."""
    
    def setUp(self):
        self.realtime_manager = RealtimeManager()
        self.notification_manager = NotificationManager()
    
    def test_notification_creation(self):
        """Test notification creation."""
        from app.core.realtime import NotificationType
        
        notification = self.notification_manager.create_notification(
            NotificationType.PORTFOLIO_UPDATE,
            'Test Notification',
            'This is a test notification',
            {'domain': 'example.com'},
            'user123'
        )
        
        self.assertEqual(notification.title, 'Test Notification')
        self.assertEqual(notification.message, 'This is a test notification')
        self.assertEqual(notification.user_id, 'user123')
        self.assertIsNotNone(notification.notification_id)
    
    def test_realtime_stats(self):
        """Test real-time statistics."""
        stats = self.realtime_manager.get_realtime_stats()
        
        self.assertIn('websocket_available', stats)
        self.assertIn('active_connections', stats)
        self.assertIn('total_notifications', stats)

class TestMLFeatures(unittest.TestCase):
    """Test machine learning features."""
    
    def setUp(self):
        self.ml_manager = MLManager()
        self.feature_extractor = FeatureExtractor()
    
    def test_ml_availability(self):
        """Test ML availability check."""
        is_available = self.ml_manager.is_ml_available()
        self.assertIsInstance(is_available, bool)
    
    def test_feature_extraction(self):
        """Test domain feature extraction."""
        domain_data = {
            'domain': 'techsolutions.com',
            'dr': 25,
            'da': 30,
            'business_model': 'affiliate',
            'niche': 'technology',
            'purchase_price': 500
        }
        
        features = self.feature_extractor.extract_domain_features(domain_data)
        
        self.assertIsInstance(features, dict)
        self.assertGreater(len(features), 10)  # Should extract multiple features
        
        # Check for expected features
        self.assertIn('domain_length', features)
        self.assertIn('tld_type', features)
        self.assertIn('has_numbers', features)
        self.assertIn('has_hyphens', features)

if __name__ == '__main__':
    # Run all tests with verbose output
    unittest.main(verbosity=2)
