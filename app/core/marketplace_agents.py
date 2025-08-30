# app/core/marketplace_agents.py
"""
Marketplace integration agents for automated buying, selling, and management.
Handles complex marketplace interactions without official APIs.
"""

from __future__ import annotations
import time
import random
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
import re
from urllib.parse import urljoin

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import undetected_chromedriver as uc
from fake_useragent import UserAgent

@dataclass
class ListingConfig:
    """Configuration for marketplace listing."""
    title: str
    description: str
    category: str
    asking_price: float
    buy_now_price: Optional[float] = None
    auction_duration: int = 7  # days
    reserve_price: Optional[float] = None
    features: List[str] = None
    images: List[str] = None
    
@dataclass
class BidConfig:
    """Configuration for automated bidding."""
    max_bid: float
    increment: float = 5.0
    snipe_seconds: int = 30
    auto_outbid: bool = True
    stop_if_exceeded: bool = True

@dataclass
class MarketplaceAction:
    """Result of marketplace action."""
    success: bool
    action_type: str
    marketplace: str
    domain: str
    details: Dict[str, Any]
    timestamp: datetime
    errors: List[str]

class BaseMarketplaceAgent:
    """Base class for marketplace automation."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.driver = None
        self.ua = UserAgent()
        self.logged_in = False
        
    def _setup_driver(self, marketplace: str) -> webdriver.Chrome:
        """Setup browser with marketplace-specific options."""
        options = uc.ChromeOptions()
        
        # Stealth settings
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument(f'--user-agent={self.ua.random}')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        if self.config.get('headless', False):
            options.add_argument('--headless')
            
        # Marketplace-specific settings
        if marketplace in ['flippa', 'godaddy']:
            options.add_argument('--disable-web-security')
            options.add_argument('--allow-running-insecure-content')
            
        driver = uc.Chrome(options=options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        # Set viewport
        driver.set_window_size(1920, 1080)
        
        return driver
    
    def _human_like_delay(self, min_seconds: float = 1.0, max_seconds: float = 3.0):
        """Add human-like delays."""
        time.sleep(random.uniform(min_seconds, max_seconds))
    
    def _type_like_human(self, element, text: str):
        """Type text with human-like timing."""
        element.clear()
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))
    
    def _scroll_to_element(self, element):
        """Scroll element into view."""
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
        self._human_like_delay(0.5, 1.0)

class FlippaMarketplaceAgent(BaseMarketplaceAgent):
    """Automated agent for Flippa marketplace."""
    
    BASE_URL = "https://flippa.com"
    
    def login(self, username: str, password: str) -> bool:
        """Login to Flippa account."""
        try:
            self.driver = self._setup_driver('flippa')
            self.driver.get(f"{self.BASE_URL}/login")
            
            # Wait for login form
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "email"))
            )
            
            # Fill login form
            email_field = self.driver.find_element(By.NAME, "email")
            password_field = self.driver.find_element(By.NAME, "password")
            
            self._type_like_human(email_field, username)
            self._human_like_delay()
            self._type_like_human(password_field, password)
            self._human_like_delay()
            
            # Submit form
            login_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            login_button.click()
            
            # Wait for redirect
            WebDriverWait(self.driver, 15).until(
                lambda driver: "dashboard" in driver.current_url or "profile" in driver.current_url
            )
            
            self.logged_in = True
            return True
            
        except Exception as e:
            print(f"Flippa login failed: {str(e)}")
            return False
    
    def create_domain_listing(self, domain: str, config: ListingConfig) -> MarketplaceAction:
        """Create a new domain listing on Flippa."""
        errors = []
        
        try:
            if not self.logged_in:
                errors.append("Not logged in to Flippa")
                return self._create_action_result(False, "create_listing", domain, {}, errors)
            
            # Navigate to create listing
            self.driver.get(f"{self.BASE_URL}/sell")
            
            # Select domain category
            WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-category='domain']"))
            ).click()
            
            self._human_like_delay()
            
            # Fill domain field
            domain_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "domain_name"))
            )
            self._type_like_human(domain_field, domain)
            
            # Fill title
            title_field = self.driver.find_element(By.NAME, "title")
            self._type_like_human(title_field, config.title)
            
            # Fill description
            description_field = self.driver.find_element(By.NAME, "description")
            self._type_like_human(description_field, config.description)
            
            # Set pricing
            if config.auction_duration > 0:
                # Auction format
                auction_radio = self.driver.find_element(By.CSS_SELECTOR, "input[value='auction']")
                auction_radio.click()
                
                starting_price_field = self.driver.find_element(By.NAME, "starting_price")
                self._type_like_human(starting_price_field, str(config.asking_price))
                
                if config.buy_now_price:
                    buy_now_field = self.driver.find_element(By.NAME, "buy_now_price")
                    self._type_like_human(buy_now_field, str(config.buy_now_price))
                
                # Set duration
                duration_select = Select(self.driver.find_element(By.NAME, "auction_duration"))
                duration_select.select_by_value(str(config.auction_duration))
                
            else:
                # Fixed price
                fixed_radio = self.driver.find_element(By.CSS_SELECTOR, "input[value='fixed']")
                fixed_radio.click()
                
                price_field = self.driver.find_element(By.NAME, "fixed_price")
                self._type_like_human(price_field, str(config.asking_price))
            
            # Add features/highlights
            if config.features:
                features_section = self.driver.find_element(By.CSS_SELECTOR, ".features-section")
                for feature in config.features[:5]:  # Limit to 5 features
                    add_feature_btn = features_section.find_element(By.CSS_SELECTOR, ".add-feature")
                    add_feature_btn.click()
                    
                    feature_input = features_section.find_elements(By.CSS_SELECTOR, ".feature-input")[-1]
                    self._type_like_human(feature_input, feature)
                    self._human_like_delay()
            
            # Submit listing
            self._human_like_delay(2, 3)
            submit_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            self._scroll_to_element(submit_btn)
            submit_btn.click()
            
            # Wait for confirmation
            WebDriverWait(self.driver, 20).until(
                lambda driver: "listing" in driver.current_url or "success" in driver.current_url
            )
            
            listing_url = self.driver.current_url
            
            return self._create_action_result(
                True, "create_listing", domain,
                {
                    "listing_url": listing_url,
                    "title": config.title,
                    "asking_price": config.asking_price,
                    "auction_duration": config.auction_duration
                },
                errors
            )
            
        except Exception as e:
            errors.append(f"Failed to create Flippa listing: {str(e)}")
            return self._create_action_result(False, "create_listing", domain, {}, errors)
    
    def place_bid(self, listing_url: str, bid_amount: float) -> MarketplaceAction:
        """Place a bid on a Flippa listing."""
        errors = []
        domain = self._extract_domain_from_url(listing_url)
        
        try:
            if not self.logged_in:
                errors.append("Not logged in to Flippa")
                return self._create_action_result(False, "place_bid", domain, {}, errors)
            
            self.driver.get(listing_url)
            
            # Wait for bid section
            bid_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "bid_amount"))
            )
            
            # Clear and enter bid
            self._type_like_human(bid_input, str(bid_amount))
            
            # Submit bid
            bid_button = self.driver.find_element(By.CSS_SELECTOR, "button[data-action='place_bid']")
            bid_button.click()
            
            # Wait for confirmation
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".bid-success, .bid-confirmation"))
            )
            
            # Check if bid was successful
            success_message = self.driver.find_elements(By.CSS_SELECTOR, ".bid-success")
            if success_message:
                return self._create_action_result(
                    True, "place_bid", domain,
                    {"bid_amount": bid_amount, "listing_url": listing_url},
                    errors
                )
            else:
                error_message = self.driver.find_element(By.CSS_SELECTOR, ".error-message").text
                errors.append(f"Bid failed: {error_message}")
                
        except Exception as e:
            errors.append(f"Failed to place bid: {str(e)}")
        
        return self._create_action_result(False, "place_bid", domain, {"bid_amount": bid_amount}, errors)
    
    def monitor_auction(self, listing_url: str, bid_config: BidConfig) -> MarketplaceAction:
        """Monitor auction and auto-bid if configured."""
        errors = []
        domain = self._extract_domain_from_url(listing_url)
        
        try:
            self.driver.get(listing_url)
            
            while True:
                # Check time remaining
                time_elem = self.driver.find_element(By.CSS_SELECTOR, ".time-remaining")
                time_text = time_elem.text.strip()
                
                # Parse time remaining
                remaining_seconds = self._parse_time_remaining(time_text)
                
                if remaining_seconds <= 0:
                    break
                
                # Check current bid
                current_bid_elem = self.driver.find_element(By.CSS_SELECTOR, ".current-bid")
                current_bid = float(re.search(r'[\d,]+\.?\d*', current_bid_elem.text.replace(',', '')).group())
                
                # Check if we should bid
                if (remaining_seconds <= bid_config.snipe_seconds and 
                    current_bid < bid_config.max_bid and
                    bid_config.auto_outbid):
                    
                    next_bid = current_bid + bid_config.increment
                    if next_bid <= bid_config.max_bid:
                        bid_result = self.place_bid(listing_url, next_bid)
                        if not bid_result.success:
                            errors.extend(bid_result.errors)
                            if bid_config.stop_if_exceeded:
                                break
                
                # Wait before next check
                check_interval = min(remaining_seconds // 4, 60)  # Check more frequently as auction ends
                time.sleep(max(check_interval, 5))
                
                # Refresh page
                self.driver.refresh()
                self._human_like_delay()
            
            return self._create_action_result(
                True, "monitor_auction", domain,
                {"final_check_completed": True},
                errors
            )
            
        except Exception as e:
            errors.append(f"Auction monitoring failed: {str(e)}")
            return self._create_action_result(False, "monitor_auction", domain, {}, errors)
    
    def _parse_time_remaining(self, time_text: str) -> int:
        """Parse time remaining text into seconds."""
        time_text = time_text.lower()
        total_seconds = 0
        
        # Parse days
        days_match = re.search(r'(\d+)d', time_text)
        if days_match:
            total_seconds += int(days_match.group(1)) * 86400
        
        # Parse hours
        hours_match = re.search(r'(\d+)h', time_text)
        if hours_match:
            total_seconds += int(hours_match.group(1)) * 3600
        
        # Parse minutes
        minutes_match = re.search(r'(\d+)m', time_text)
        if minutes_match:
            total_seconds += int(minutes_match.group(1)) * 60
        
        return total_seconds
    
    def _extract_domain_from_url(self, url: str) -> str:
        """Extract domain name from listing URL."""
        # This would need to be implemented based on Flippa's URL structure
        return re.search(r'/([^/]+)/?$', url).group(1) if url else "unknown"
    
    def _create_action_result(self, success: bool, action_type: str, 
                            domain: str, details: Dict[str, Any], 
                            errors: List[str]) -> MarketplaceAction:
        """Create standardized action result."""
        return MarketplaceAction(
            success=success,
            action_type=action_type,
            marketplace="flippa",
            domain=domain,
            details=details,
            timestamp=datetime.now(),
            errors=errors
        )
    
    def __del__(self):
        """Cleanup driver on deletion."""
        if self.driver:
            self.driver.quit()

class GoDaddyAuctionsAgent(BaseMarketplaceAgent):
    """Automated agent for GoDaddy Auctions."""
    
    BASE_URL = "https://auctions.godaddy.com"
    
    def login(self, username: str, password: str) -> bool:
        """Login to GoDaddy account."""
        try:
            self.driver = self._setup_driver('godaddy')
            self.driver.get(f"{self.BASE_URL}/login")
            
            # Wait for login form
            username_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            
            # Fill credentials
            self._type_like_human(username_field, username)
            
            password_field = self.driver.find_element(By.ID, "password")
            self._type_like_human(password_field, password)
            
            # Submit
            login_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            login_button.click()
            
            # Wait for dashboard
            WebDriverWait(self.driver, 15).until(
                lambda driver: "dashboard" in driver.current_url or "portfolio" in driver.current_url
            )
            
            self.logged_in = True
            return True
            
        except Exception as e:
            print(f"GoDaddy login failed: {str(e)}")
            return False
    
    def place_backorder(self, domain: str, max_bid: float) -> MarketplaceAction:
        """Place a backorder on expiring domain."""
        errors = []
        
        try:
            if not self.logged_in:
                errors.append("Not logged in to GoDaddy")
                return self._create_action_result(False, "backorder", domain, {}, errors)
            
            # Search for domain
            search_url = f"{self.BASE_URL}/search?q={domain}"
            self.driver.get(search_url)
            
            # Find domain in results
            domain_link = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, f"//a[contains(text(), '{domain}')]"))
            )
            domain_link.click()
            
            # Place backorder
            backorder_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".backorder-btn, .place-backorder"))
            )
            backorder_button.click()
            
            # Set max bid if required
            max_bid_field = self.driver.find_elements(By.NAME, "max_bid")
            if max_bid_field:
                self._type_like_human(max_bid_field[0], str(max_bid))
            
            # Confirm backorder
            confirm_button = self.driver.find_element(By.CSS_SELECTOR, ".confirm-backorder")
            confirm_button.click()
            
            # Wait for confirmation
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".backorder-success"))
            )
            
            return self._create_action_result(
                True, "backorder", domain,
                {"max_bid": max_bid},
                errors
            )
            
        except Exception as e:
            errors.append(f"Backorder failed: {str(e)}")
            return self._create_action_result(False, "backorder", domain, {"max_bid": max_bid}, errors)
    
    def _create_action_result(self, success: bool, action_type: str,
                            domain: str, details: Dict[str, Any],
                            errors: List[str]) -> MarketplaceAction:
        """Create standardized action result."""
        return MarketplaceAction(
            success=success,
            action_type=action_type,
            marketplace="godaddy",
            domain=domain,
            details=details,
            timestamp=datetime.now(),
            errors=errors
        )

class MarketplaceOrchestrator:
    """Orchestrates actions across multiple marketplaces."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.agents = {}
        self.credentials = config.get('credentials', {})
        
    def initialize_agents(self) -> Dict[str, bool]:
        """Initialize and login to all configured marketplaces."""
        results = {}
        
        # Initialize Flippa
        if 'flippa' in self.credentials:
            try:
                flippa_agent = FlippaMarketplaceAgent(self.config)
                creds = self.credentials['flippa']
                login_success = flippa_agent.login(creds['username'], creds['password'])
                
                if login_success:
                    self.agents['flippa'] = flippa_agent
                    results['flippa'] = True
                else:
                    results['flippa'] = False
                    
            except Exception as e:
                print(f"Failed to initialize Flippa: {str(e)}")
                results['flippa'] = False
        
        # Initialize GoDaddy
        if 'godaddy' in self.credentials:
            try:
                godaddy_agent = GoDaddyAuctionsAgent(self.config)
                creds = self.credentials['godaddy']
                login_success = godaddy_agent.login(creds['username'], creds['password'])
                
                if login_success:
                    self.agents['godaddy'] = godaddy_agent
                    results['godaddy'] = True
                else:
                    results['godaddy'] = False
                    
            except Exception as e:
                print(f"Failed to initialize GoDaddy: {str(e)}")
                results['godaddy'] = False
        
        return results
    
    def bulk_list_domains(self, domains: List[Dict[str, Any]]) -> List[MarketplaceAction]:
        """List multiple domains across marketplaces."""
        results = []
        
        for domain_data in domains:
            domain = domain_data['domain']
            marketplaces = domain_data.get('marketplaces', ['flippa'])
            
            for marketplace in marketplaces:
                if marketplace in self.agents:
                    agent = self.agents[marketplace]
                    
                    # Create listing configuration
                    listing_config = ListingConfig(
                        title=domain_data.get('title', f"{domain} - Premium Domain"),
                        description=domain_data.get('description', f"High-quality domain: {domain}"),
                        category=domain_data.get('category', 'domain'),
                        asking_price=domain_data.get('price', 500),
                        buy_now_price=domain_data.get('buy_now_price'),
                        auction_duration=domain_data.get('auction_duration', 7),
                        features=domain_data.get('features', [])
                    )
                    
                    if marketplace == 'flippa':
                        result = agent.create_domain_listing(domain, listing_config)
                        results.append(result)
                        
                        # Add delay between listings
                        time.sleep(random.uniform(30, 60))
        
        return results
    
    def monitor_active_auctions(self) -> List[MarketplaceAction]:
        """Monitor all active auctions for auto-bidding."""
        results = []
        
        # This would track auctions from a database or config
        active_auctions = self.config.get('active_auctions', [])
        
        for auction in active_auctions:
            marketplace = auction['marketplace']
            if marketplace in self.agents:
                agent = self.agents[marketplace]
                
                bid_config = BidConfig(
                    max_bid=auction.get('max_bid', 100),
                    increment=auction.get('increment', 5),
                    snipe_seconds=auction.get('snipe_seconds', 30),
                    auto_outbid=auction.get('auto_outbid', True)
                )
                
                if marketplace == 'flippa':
                    result = agent.monitor_auction(auction['url'], bid_config)
                    results.append(result)
        
        return results
    
    def cleanup(self):
        """Cleanup all agents."""
        for agent in self.agents.values():
            if hasattr(agent, 'driver') and agent.driver:
                agent.driver.quit()