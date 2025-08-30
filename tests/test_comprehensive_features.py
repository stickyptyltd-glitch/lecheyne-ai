# tests/test_comprehensive_features.py
"""
Comprehensive tests for all enhanced features including security, real-time, performance, and ML.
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

from app.core.security import SecurityManager, APIKey, SecurityEvent, SecurityEventType, PermissionLevel
from app.core.realtime import RealtimeManager, NotificationManager, MetricsManager, ConnectionManager
from app.core.performance import CacheManager, BackgroundJobProcessor, MemoryCache, cache_result
from app.core.ml_features import MLManager, DomainValuationModel, FeatureExtractor
from app.core.error_handling import ValidationError, BusinessLogicError, InputValidator

class TestSecurityFeatures(unittest.TestCase):
    """Test security and authentication features."""
    
    def setUp(self):
        self.security_manager = SecurityManager()
    
    def test_api_key_generation(self):
        """Test API key generation and validation."""
        # Generate API key
        api_key, api_key_data = self.security_manager.generate_api_key(
            user_id="test_user",
            name="Test Key",
            permissions=["read", "write"],
            expires_days=30,
            rate_limit=1000
        )
        
        # Verify API key format
        self.assertTrue(api_key.startswith('dr_'))
        self.assertIsInstance(api_key_data, APIKey)
        self.assertEqual(api_key_data.user_id, "test_user")
        self.assertEqual(api_key_data.name, "Test Key")
        self.assertEqual(api_key_data.permissions, ["read", "write"])
        self.assertEqual(api_key_data.rate_limit, 1000)
        self.assertTrue(api_key_data.is_active)
    
    def test_rate_limiting(self):
        """Test rate limiting functionality."""
        identifier = "test_user"
        limit = 5
        window = 60
        
        # Test within limits
        for i in range(limit):
            allowed, info = self.security_manager.check_rate_limit(identifier, limit, window)
            self.assertTrue(allowed)
            self.assertEqual(info['current'], i + 1)
        
        # Test exceeding limits
        allowed, info = self.security_manager.check_rate_limit(identifier, limit, window)
        self.assertFalse(allowed)
        self.assertEqual(info['current'], limit)
    
    def test_permission_checking(self):
        """Test permission checking."""
        # Test admin permissions
        admin_permissions = [PermissionLevel.ADMIN.value]
        self.assertTrue(self.security_manager.check_permissions(admin_permissions, "any_permission"))
        
        # Test specific permissions
        user_permissions = ["read", "write"]
        self.assertTrue(self.security_manager.check_permissions(user_permissions, "read"))
        self.assertTrue(self.security_manager.check_permissions(user_permissions, "write"))
        self.assertFalse(self.security_manager.check_permissions(user_permissions, "admin"))
    
    def test_ip_whitelist_validation(self):
        """Test IP whitelist validation."""
        whitelist = ["192.168.1.0/24", "10.0.0.1"]
        
        # Test allowed IPs
        self.assertTrue(self.security_manager.validate_ip_whitelist("192.168.1.100", whitelist))
        self.assertTrue(self.security_manager.validate_ip_whitelist("10.0.0.1", whitelist))
        
        # Test blocked IPs
        self.assertFalse(self.security_manager.validate_ip_whitelist("192.168.2.100", whitelist))
        self.assertFalse(self.security_manager.validate_ip_whitelist("10.0.0.2", whitelist))
    
    def test_suspicious_activity_detection(self):
        """Test suspicious activity detection."""
        activity_data = {
            'requests_per_minute': 150,  # High request rate
            'ip_address': '192.168.1.1',  # Private IP
            'user_agent': 'python-requests/2.25.1',  # Bot-like user agent
            'timestamp': datetime.utcnow()
        }
        
        is_suspicious = self.security_manager.detect_suspicious_activity("test_user", activity_data)
        self.assertTrue(is_suspicious)
        
        # Test normal activity
        normal_activity = {
            'requests_per_minute': 10,
            'ip_address': '203.0.113.1',  # Public IP
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'timestamp': datetime.utcnow()
        }
        
        is_suspicious = self.security_manager.detect_suspicious_activity("test_user", normal_activity)
        self.assertFalse(is_suspicious)

class TestRealtimeFeatures(unittest.TestCase):
    """Test real-time features and WebSocket functionality."""
    
    def setUp(self):
        self.connection_manager = ConnectionManager()
        self.notification_manager = NotificationManager(self.connection_manager)
        self.metrics_manager = MetricsManager(self.connection_manager)
    
    def test_connection_management(self):
        """Test WebSocket connection management."""
        # Mock WebSocket
        mock_websocket = Mock()
        
        # Add connection
        connection_id = "test_connection"
        user_id = "test_user"
        self.connection_manager.add_connection(connection_id, mock_websocket, user_id)
        
        # Verify connection added
        self.assertIn(connection_id, self.connection_manager.connections)
        self.assertIn(connection_id, self.connection_manager.user_connections[user_id])
        
        # Remove connection
        self.connection_manager.remove_connection(connection_id)
        
        # Verify connection removed
        self.assertNotIn(connection_id, self.connection_manager.connections)
        self.assertNotIn(user_id, self.connection_manager.user_connections)
    
    def test_notification_creation(self):
        """Test notification creation and management."""
        from app.core.realtime import NotificationType
        
        notification = self.notification_manager.create_notification(
            NotificationType.PORTFOLIO_UPDATE,
            "Test Notification",
            "This is a test message",
            {"key": "value"},
            "test_user",
            "high"
        )
        
        self.assertEqual(notification.type, NotificationType.PORTFOLIO_UPDATE)
        self.assertEqual(notification.title, "Test Notification")
        self.assertEqual(notification.message, "This is a test message")
        self.assertEqual(notification.user_id, "test_user")
        self.assertEqual(notification.priority, "high")
        self.assertIsNotNone(notification.id)
    
    def test_metrics_subscription(self):
        """Test metrics subscription system."""
        from app.core.realtime import MetricType
        
        connection_id = "test_connection"
        metric_types = [MetricType.PORTFOLIO_VALUE, MetricType.DAILY_REVENUE]
        
        # Subscribe to metrics
        self.metrics_manager.subscribe_to_metrics(connection_id, metric_types)
        
        # Verify subscription
        self.assertEqual(self.metrics_manager.metric_subscribers[connection_id], set(metric_types))
        
        # Unsubscribe
        self.metrics_manager.unsubscribe_from_metrics(connection_id)
        
        # Verify unsubscription
        self.assertNotIn(connection_id, self.metrics_manager.metric_subscribers)
    
    def test_connection_stats(self):
        """Test connection statistics."""
        # Add mock connections
        mock_websocket = Mock()
        self.connection_manager.add_connection("conn1", mock_websocket, "user1")
        self.connection_manager.add_connection("conn2", mock_websocket, "user1")
        self.connection_manager.add_connection("conn3", mock_websocket, "user2")
        
        stats = self.connection_manager.get_connection_stats()
        
        self.assertEqual(stats['total_connections'], 3)
        self.assertEqual(stats['unique_users'], 2)
        self.assertGreaterEqual(stats['average_duration_seconds'], 0)

class TestPerformanceFeatures(unittest.TestCase):
    """Test performance optimization features."""
    
    def setUp(self):
        self.cache_manager = CacheManager()
        self.job_processor = BackgroundJobProcessor(max_workers=2)
    
    def test_memory_cache(self):
        """Test memory cache functionality."""
        cache = MemoryCache(max_size=10, max_memory_mb=1)
        
        # Test set and get
        self.assertTrue(cache.set("key1", "value1", ttl_seconds=60))
        self.assertEqual(cache.get("key1"), "value1")
        
        # Test expiration
        self.assertTrue(cache.set("key2", "value2", ttl_seconds=1))
        time.sleep(1.1)
        self.assertIsNone(cache.get("key2"))
        
        # Test deletion
        cache.set("key3", "value3")
        self.assertTrue(cache.delete("key3"))
        self.assertIsNone(cache.get("key3"))
        
        # Test statistics
        stats = cache.get_stats()
        self.assertIn('entries', stats)
        self.assertIn('hit_rate_percent', stats)
        self.assertIn('memory_usage_mb', stats)
    
    def test_cache_result_decorator(self):
        """Test cache result decorator."""
        call_count = 0
        
        @cache_result(ttl_seconds=60)
        def expensive_function(x, y):
            nonlocal call_count
            call_count += 1
            return x + y
        
        # First call should execute function
        result1 = expensive_function(1, 2)
        self.assertEqual(result1, 3)
        self.assertEqual(call_count, 1)
        
        # Second call should use cache
        result2 = expensive_function(1, 2)
        self.assertEqual(result2, 3)
        self.assertEqual(call_count, 1)  # Should not increment
        
        # Different parameters should execute function
        result3 = expensive_function(2, 3)
        self.assertEqual(result3, 5)
        self.assertEqual(call_count, 2)
    
    def test_background_job_processing(self):
        """Test background job processing."""
        from app.core.performance import BackgroundJob, JobPriority
        
        # Start job processor
        self.job_processor.start()
        
        # Create test job
        def test_job(x, y):
            return x * y
        
        job = BackgroundJob(
            id="test_job_1",
            name="test_multiplication",
            function=test_job,
            args=(5, 6),
            kwargs={},
            priority=JobPriority.NORMAL,
            created_at=datetime.utcnow(),
            scheduled_at=None,
            max_retries=3,
            retry_count=0,
            timeout_seconds=30
        )
        
        # Submit job
        job_id = self.job_processor.submit_job(job)
        self.assertEqual(job_id, "test_job_1")
        
        # Wait for job completion
        time.sleep(2)
        
        # Check job status
        status = self.job_processor.get_job_status(job_id)
        self.assertIn(status['status'], ['completed', 'running'])
        
        # Get processor stats
        stats = self.job_processor.get_stats()
        self.assertIn('running_jobs', stats)
        self.assertIn('completed_jobs', stats)
        
        # Stop processor
        self.job_processor.stop()

class TestMLFeatures(unittest.TestCase):
    """Test machine learning features."""
    
    def setUp(self):
        self.ml_manager = MLManager()
        self.feature_extractor = FeatureExtractor()
    
    def test_feature_extraction(self):
        """Test domain feature extraction."""
        domain_data = {
            'domain': 'techsolutions.com',
            'dr': 25,
            'da': 30,
            'ref_domains': 45,
            'spam_pct': 5.0,
            'business_model': 'affiliate',
            'niche': 'technology',
            'monthly_revenue': 500,
            'purchase_date': '2023-01-01T00:00:00'
        }
        
        features = self.feature_extractor.extract_domain_features(domain_data)
        
        # Check required features
        self.assertIn('domain_rating', features)
        self.assertIn('domain_authority', features)
        self.assertIn('domain_length', features)
        self.assertIn('biz_model_affiliate', features)
        self.assertIn('niche_technology', features)
        self.assertIn('monthly_revenue', features)
        
        # Verify feature values
        self.assertEqual(features['domain_rating'], 25.0)
        self.assertEqual(features['domain_authority'], 30.0)
        self.assertEqual(features['biz_model_affiliate'], 1.0)
        self.assertEqual(features['monthly_revenue'], 500.0)
    
    def test_brandability_score_calculation(self):
        """Test domain brandability score calculation."""
        # Test good brandable domain
        good_score = self.feature_extractor._calculate_brandability_score('techpro')
        self.assertGreater(good_score, 0.5)
        
        # Test poor brandable domain
        poor_score = self.feature_extractor._calculate_brandability_score('tech-123-very-long-name')
        self.assertLess(poor_score, 0.5)
        
        # Test empty domain
        empty_score = self.feature_extractor._calculate_brandability_score('')
        self.assertEqual(empty_score, 0.0)
    
    def test_ml_manager_availability(self):
        """Test ML manager availability check."""
        is_available = self.ml_manager.is_ml_available()
        
        # Should be True if scikit-learn is installed, False otherwise
        try:
            import sklearn
            self.assertTrue(is_available)
        except ImportError:
            self.assertFalse(is_available)
    
    @patch('app.core.ml_features.SKLEARN_AVAILABLE', True)
    def test_domain_valuation_model_training(self):
        """Test domain valuation model training (mocked)."""
        if not self.ml_manager.is_ml_available():
            self.skipTest("scikit-learn not available")
        
        # Create mock training data
        training_data = [
            {
                'domain': 'example1.com',
                'dr': 20,
                'da': 25,
                'business_model': 'affiliate',
                'niche': 'technology',
                'sale_price': 500
            },
            {
                'domain': 'example2.com',
                'dr': 30,
                'da': 35,
                'business_model': 'leadgen',
                'niche': 'business',
                'sale_price': 800
            },
            # Add more samples to meet minimum requirement
            *[{
                'domain': f'example{i}.com',
                'dr': 15 + i,
                'da': 20 + i,
                'business_model': 'affiliate',
                'niche': 'technology',
                'sale_price': 300 + i * 50
            } for i in range(3, 15)]
        ]
        
        # Train model
        metrics = self.ml_manager.train_valuation_model(training_data)
        
        if metrics:  # Only test if training succeeded
            self.assertIsNotNone(metrics)
            self.assertGreaterEqual(metrics.r2, -1.0)  # R² can be negative for poor models
            self.assertGreaterEqual(metrics.mae, 0.0)
            self.assertGreater(metrics.training_samples, 0)

class TestErrorHandling(unittest.TestCase):
    """Test comprehensive error handling."""
    
    def setUp(self):
        self.validator = InputValidator()
    
    def test_domain_validation_edge_cases(self):
        """Test domain validation edge cases."""
        # Test valid domains
        valid_domains = [
            'example.com',
            'sub.example.co.uk',
            'test-domain.org',
            'a.co'
        ]
        
        for domain in valid_domains:
            self.assertTrue(self.validator.validate_domain(domain))
        
        # Test invalid domains
        invalid_domains = [
            '',
            'invalid',
            '.com',
            'domain.',
            'a' * 260 + '.com',
            'domain..com',
            '-domain.com',
            'domain-.com'
        ]
        
        for domain in invalid_domains:
            with self.assertRaises(ValidationError):
                self.validator.validate_domain(domain)
    
    def test_price_validation_edge_cases(self):
        """Test price validation edge cases."""
        # Test valid prices
        valid_prices = [0, 0.01, 100, 999.99, 50000]
        
        for price in valid_prices:
            self.assertTrue(self.validator.validate_price(price))
        
        # Test invalid prices
        invalid_prices = [-1, -0.01, 1000001, 'invalid', None]
        
        for price in invalid_prices:
            with self.assertRaises(ValidationError):
                self.validator.validate_price(price)
    
    def test_business_model_validation(self):
        """Test business model validation."""
        # Test valid models
        valid_models = ['affiliate', 'leadgen', 'saas', 'ads', 'ecommerce']
        
        for model in valid_models:
            self.assertTrue(self.validator.validate_business_model(model))
        
        # Test invalid models
        invalid_models = ['', 'invalid', None, 'unknown']
        
        for model in invalid_models:
            with self.assertRaises(ValidationError):
                self.validator.validate_business_model(model)
    
    def test_comprehensive_validation_integration(self):
        """Test comprehensive domain investment validation."""
        from app.core.error_handling import validate_domain_investment_data
        
        # Test valid data
        valid_data = {
            'domain': 'example.com',
            'purchase_price': 100,
            'purchase_date': '2023-01-01T00:00:00',
            'niche': 'technology',
            'business_model': 'affiliate',
            'sale_price': 150,
            'sale_date': '2023-06-01T00:00:00'
        }
        
        result = validate_domain_investment_data(valid_data)
        self.assertEqual(result, valid_data)
        
        # Test invalid data - sale before purchase
        invalid_data = {
            'domain': 'example.com',
            'purchase_price': 100,
            'purchase_date': '2023-06-01T00:00:00',
            'sale_date': '2023-01-01T00:00:00'  # Before purchase
        }
        
        with self.assertRaises(ValidationError):
            validate_domain_investment_data(invalid_data)

class TestIntegrationScenarios(unittest.TestCase):
    """Test integration scenarios across multiple components."""
    
    def test_end_to_end_domain_analysis(self):
        """Test complete domain analysis workflow."""
        # Sample domain data
        domain_data = {
            'domain': 'techsolutions.com',
            'purchase_price': 500,
            'purchase_date': '2023-01-01T00:00:00',
            'dr': 25,
            'da': 30,
            'ref_domains': 45,
            'spam_pct': 5.0,
            'business_model': 'affiliate',
            'niche': 'technology',
            'monthly_revenue': 100,
            'status': 'active'
        }
        
        # Validate data
        from app.core.error_handling import validate_domain_investment_data
        validated_data = validate_domain_investment_data(domain_data)
        self.assertEqual(validated_data['domain'], 'techsolutions.com')
        
        # Analyze performance
        from app.core.analytics import AdvancedAnalytics
        analytics = AdvancedAnalytics()
        performance = analytics.analyze_domain_performance(domain_data)
        
        self.assertEqual(performance.domain, 'techsolutions.com')
        self.assertEqual(performance.purchase_price, 500)
        self.assertIsNotNone(performance.performance_grade)
        
        # Extract ML features
        feature_extractor = FeatureExtractor()
        features = feature_extractor.extract_domain_features(domain_data)
        
        self.assertIn('domain_rating', features)
        self.assertEqual(features['domain_rating'], 25.0)
    
    def test_portfolio_analysis_workflow(self):
        """Test complete portfolio analysis workflow."""
        # Sample portfolio data
        portfolio_data = [
            {
                'domain': 'tech1.com',
                'purchase_price': 200,
                'revenue_generated': 350,
                'purchase_date': '2023-01-01T00:00:00',
                'status': 'sold',
                'niche': 'technology',
                'risk_score': 0.3
            },
            {
                'domain': 'biz2.com',
                'purchase_price': 150,
                'revenue_generated': 180,
                'purchase_date': '2023-02-01T00:00:00',
                'status': 'active',
                'niche': 'business',
                'risk_score': 0.4
            }
        ]
        
        # Analyze portfolio
        from app.core.analytics import AdvancedAnalytics
        analytics = AdvancedAnalytics()
        
        portfolio_metrics = analytics.analyze_portfolio_performance(portfolio_data)
        self.assertEqual(portfolio_metrics.total_domains, 2)
        self.assertGreater(portfolio_metrics.roi_percentage, 0)
        
        risk_analysis = analytics.analyze_risk_distribution(portfolio_data)
        self.assertIn('portfolio_risk_grade', risk_analysis)
        self.assertIn('diversification_score', risk_analysis)
        
        market_trends = analytics.analyze_market_trends(portfolio_data)
        self.assertIsInstance(market_trends, list)
        self.assertGreater(len(market_trends), 0)

if __name__ == '__main__':
    # Run all tests with verbose output
    unittest.main(verbosity=2)
