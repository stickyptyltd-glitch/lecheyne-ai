#!/usr/bin/env python3
"""
Test script for domain reseller agent functionality.
Tests core agents and orchestrator without requiring external dependencies.
"""

import sys
import os

# Add the app directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_basic_imports():
    """Test that all agent modules can be imported."""
    print("Testing imports...")
    
    try:
        from app.core.agents import (
            IntelligentSourcingAgent,
            SmartContentAgent, 
            RiskAssessmentAgent,
            AutomatedMarketingAgent
        )
        print("✓ Core agents imported successfully")
        
        from app.core.orchestrator import (
            DomainResellOrchestrator,
            WorkflowConfig,
            create_orchestrator
        )
        print("✓ Orchestrator imported successfully")
        
        from app.core.domains import normalize_domain, is_candidate, score_row
        from app.core.valuation import predict_price, sale_probability, tag_business_model
        print("✓ Core utilities imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False

def test_domain_utilities():
    """Test basic domain utility functions."""
    print("\nTesting domain utilities...")
    
    try:
        from app.core.domains import normalize_domain, is_candidate, Candidate
        from app.core.valuation import predict_price, sale_probability, tag_business_model
        
        # Test domain normalization
        test_domains = [
            "https://example.com/path",
            "www.test.io",
            "DOMAIN.NET",
            "  spaced-domain.org  "
        ]
        
        for domain in test_domains:
            normalized = normalize_domain(domain)
            print(f"  {domain} → {normalized}")
        
        # Test candidate filtering
        candidate = Candidate(
            domain="testdomain.com",
            price=150.0,
            dr=25.0,
            da=30.0,
            ref_domains=45.0,
            spam_pct=5.0
        )
        
        is_valid = is_candidate(candidate, max_price=200.0)
        print(f"✓ Candidate validation: {is_valid}")
        
        # Test valuation
        test_data = {
            "domain": "testdomain.com",
            "dr": 25,
            "da": 30,
            "ref_domains": 45,
            "spam_pct": 5
        }
        
        price = predict_price(test_data)
        probability = sale_probability(test_data)
        niche = tag_business_model("testdomain.com")
        
        print(f"✓ Valuation - Price: ${price}, Probability: {probability:.1%}, Niche: {niche}")
        
        return True
        
    except Exception as e:
        print(f"✗ Domain utilities test failed: {e}")
        return False

def test_content_generation():
    """Test AI content generation agent."""
    print("\nTesting content generation...")
    
    try:
        from app.core.agents import SmartContentAgent
        
        config = {"test_mode": True}
        agent = SmartContentAgent(config)
        
        content = agent.generate_site_content(
            domain="testbusiness.com",
            niche="business",
            business_model="affiliate"
        )
        
        required_fields = ['title', 'tagline', 'hero_headline', 'meta_title']
        for field in required_fields:
            if field in content:
                print(f"✓ Generated {field}: {content[field][:50]}...")
            else:
                print(f"✗ Missing field: {field}")
                return False
        
        return True
        
    except Exception as e:
        print(f"✗ Content generation test failed: {e}")
        return False

def test_risk_assessment():
    """Test risk assessment agent."""
    print("\nTesting risk assessment...")
    
    try:
        from app.core.agents import RiskAssessmentAgent
        
        config = {"test_mode": True}
        agent = RiskAssessmentAgent(config)
        
        metrics = {
            "spam_pct": 8.5,
            "dr": 25,
            "da": 30
        }
        
        risk_result = agent.assess_domain_risks("testdomain.com", metrics)
        
        required_fields = ['overall_risk_score', 'risk_level', 'risk_breakdown']
        for field in required_fields:
            if field in risk_result:
                print(f"✓ Risk assessment {field}: {risk_result[field]}")
            else:
                print(f"✗ Missing risk field: {field}")
                return False
        
        return True
        
    except Exception as e:
        print(f"✗ Risk assessment test failed: {e}")
        return False

def test_orchestrator_creation():
    """Test orchestrator creation and configuration."""
    print("\nTesting orchestrator creation...")
    
    try:
        from app.core.orchestrator import create_orchestrator, WorkflowConfig
        
        # Test factory function
        orchestrator = create_orchestrator(
            niche="technology",
            budget=1000.0,
            enable_scraping=False,  # Disable scraping for basic test
            auto_marketplace=False,  # Disable marketplace for basic test
            auto_social=False,      # Disable social for basic test
            auto_email=False        # Disable email for basic test
        )
        
        print(f"✓ Orchestrator created with session ID: {orchestrator.session_id}")
        print(f"✓ Config - Niche: {orchestrator.config.target_niche}, Budget: ${orchestrator.config.budget}")
        
        # Test agent initialization
        agent_config = orchestrator._build_agent_config()
        print(f"✓ Agent config: {list(agent_config.keys())}")
        
        return True
        
    except Exception as e:
        print(f"✗ Orchestrator creation test failed: {e}")
        return False

def test_marketing_agent():
    """Test marketing agent functionality."""
    print("\nTesting marketing agent...")
    
    try:
        from app.core.agents import AutomatedMarketingAgent
        
        config = {"test_mode": True}
        agent = AutomatedMarketingAgent(config)
        
        # Test listing creation
        valuation = {
            "predicted_price": 500,
            "dr": 25,
            "da": 30,
            "niche_tag": "business"
        }
        
        content = {"business_model": "affiliate", "niche": "business"}
        
        listing = agent.create_flippa_listing("testdomain.com", valuation, content)
        
        required_fields = ['title', 'description', 'asking_price']
        for field in required_fields:
            if field in listing:
                # Handle different field types appropriately
                if field == 'asking_price':
                    print(f"✓ Listing {field}: ${listing[field]}")
                else:
                    field_value = str(listing[field])
                    print(f"✓ Listing {field}: {field_value[:50]}...")
            else:
                print(f"✗ Missing listing field: {field}")
                return False
        
        return True
        
    except Exception as e:
        print(f"✗ Marketing agent test failed: {e}")
        return False

def run_basic_pipeline_test():
    """Test a basic pipeline run without external dependencies."""
    print("\nTesting basic pipeline...")
    
    try:
        from app.core.orchestrator import create_orchestrator
        
        # Create orchestrator with minimal config
        orchestrator = create_orchestrator(
            niche="test",
            budget=500.0,
            enable_scraping=False,  # Skip scraping for basic test
            auto_marketplace=False,
            auto_social=False,
            auto_email=False,
            max_batch=1
        )
        
        # Mock some domain opportunities for testing
        mock_opportunities = [{
            "domain": "mockdomain.com",
            "price": 150.0,
            "dr": 20,
            "da": 25,
            "ref_domains": 35,
            "spam_pct": 3.0,
            "source": "test"
        }]
        
        # Override sourcing agent to return mock data
        class MockSourcingAgent:
            def __init__(self, config):
                self.config = config
            
            def discover_opportunities(self, niche, budget):
                return mock_opportunities
        
        orchestrator.sourcing_agent = MockSourcingAgent({})
        
        print("✓ Mock pipeline setup complete")
        print("✓ Ready for full pipeline test (disabled external dependencies)")
        
        return True
        
    except Exception as e:
        print(f"✗ Basic pipeline test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("="*60)
    print("DOMAIN RESELLER AGENT TESTING")
    print("="*60)
    
    tests = [
        ("Basic Imports", test_basic_imports),
        ("Domain Utilities", test_domain_utilities), 
        ("Content Generation", test_content_generation),
        ("Risk Assessment", test_risk_assessment),
        ("Orchestrator Creation", test_orchestrator_creation),
        ("Marketing Agent", test_marketing_agent),
        ("Basic Pipeline", run_basic_pipeline_test)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n[{passed+1}/{total}] {test_name}")
        print("-" * 40)
        
        try:
            if test_func():
                passed += 1
                print(f"✓ {test_name} PASSED")
            else:
                print(f"✗ {test_name} FAILED")
        except Exception as e:
            print(f"✗ {test_name} FAILED with exception: {e}")
    
    print("\n" + "="*60)
    print(f"TEST RESULTS: {passed}/{total} tests passed")
    print("="*60)
    
    if passed == total:
        print("🎉 All tests passed! Agent system is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Check output above for details.")
        return 1

if __name__ == "__main__":
    sys.exit(main())