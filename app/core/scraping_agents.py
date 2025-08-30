# app/core/scraping_agents.py
"""
Web scraping agents for sites without APIs.
Handles domain marketplaces, social media, forums, and other platforms.
"""

from __future__ import annotations
import asyncio
import time
import random
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
import re
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
import cloudscraper
from fake_useragent import UserAgent
import httpx
import aiohttp
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import undetected_chromedriver as uc

@dataclass
class ScrapingResult:
    """Result from a scraping operation."""
    success: bool
    data: Dict[str, Any]
    source: str
    scraped_at: datetime
    errors: List[str]
    total_items: int

class BaseScraper:
    """Base scraper with common functionality."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.ua = UserAgent()
        self.session = cloudscraper.create_scraper()
        self.rate_limit = config.get('rate_limit', 2.0)  # seconds between requests
        
    def _get_headers(self) -> Dict[str, str]:
        """Generate realistic headers."""
        return {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
    
    def _respect_rate_limit(self):
        """Apply rate limiting."""
        time.sleep(random.uniform(self.rate_limit, self.rate_limit * 1.5))
    
    def _extract_text_safely(self, element, default: str = "") -> str:
        """Safely extract text from BeautifulSoup element."""
        return element.get_text(strip=True) if element else default
    
    def _extract_number(self, text: str) -> float:
        """Extract number from text string."""
        numbers = re.findall(r'[\d,]+\.?\d*', text.replace(',', ''))
        return float(numbers[0]) if numbers else 0.0

class ExpiredDomainsNetScraper(BaseScraper):
    """Scraper for ExpiredDomains.net."""
    
    BASE_URL = "https://www.expireddomains.net"
    
    def scrape_expired_domains(self, 
                             min_da: int = 10, 
                             max_price: float = 500,
                             tlds: List[str] = None) -> ScrapingResult:
        """Scrape expired domains with filters."""
        tlds = tlds or ['com', 'net', 'org', 'io']
        domains = []
        errors = []
        
        try:
            for tld in tlds:
                self._respect_rate_limit()
                
                # Build search URL with filters
                params = {
                    'fda': min_da,
                    'fmozda': min_da,
                    'fpriceend': max_price,
                    'fdomain': tld
                }
                
                url = f"{self.BASE_URL}/domain-name-search/"
                response = self.session.get(url, params=params, headers=self._get_headers())
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    domain_rows = soup.find_all('tr', {'class': 'row1'}) + soup.find_all('tr', {'class': 'row2'})
                    
                    for row in domain_rows:
                        try:
                            domain_data = self._parse_domain_row(row)
                            if domain_data:
                                domains.append(domain_data)
                        except Exception as e:
                            errors.append(f"Error parsing domain row: {str(e)}")
                            
                else:
                    errors.append(f"Failed to fetch {tld} domains: HTTP {response.status_code}")
                    
        except Exception as e:
            errors.append(f"Scraping failed: {str(e)}")
        
        return ScrapingResult(
            success=len(domains) > 0,
            data={'domains': domains},
            source='expireddomains.net',
            scraped_at=datetime.now(),
            errors=errors,
            total_items=len(domains)
        )
    
    def _parse_domain_row(self, row) -> Optional[Dict[str, Any]]:
        """Parse a domain row from the table."""
        try:
            cells = row.find_all('td')
            if len(cells) < 8:
                return None
                
            domain_link = cells[1].find('a')
            domain = domain_link.get_text(strip=True) if domain_link else ""
            
            if not domain:
                return None
                
            return {
                'domain': domain,
                'da': self._extract_number(self._extract_text_safely(cells[3])),
                'dr': self._extract_number(self._extract_text_safely(cells[4])),
                'backlinks': self._extract_number(self._extract_text_safely(cells[5])),
                'ref_domains': self._extract_number(self._extract_text_safely(cells[6])),
                'price': self._extract_number(self._extract_text_safely(cells[7])),
                'source': 'expireddomains.net',
                'scraped_at': datetime.now().isoformat()
            }
            
        except Exception:
            return None

class GoDaddyAuctionsScraper(BaseScraper):
    """Scraper for GoDaddy Auctions."""
    
    BASE_URL = "https://auctions.godaddy.com"
    
    def scrape_auctions(self, 
                       max_price: float = 500,
                       ending_soon: bool = True) -> ScrapingResult:
        """Scrape GoDaddy domain auctions."""
        domains = []
        errors = []
        
        try:
            # Build search URL
            params = {
                'checkAvail': 0,
                'tld': 'COM,NET,ORG,IO',
                'priceHigh': int(max_price),
                'length': '1-63'
            }
            
            if ending_soon:
                params['sort'] = 'time'
                
            url = f"{self.BASE_URL}/en/listings"
            response = self.session.get(url, params=params, headers=self._get_headers())
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Parse auction listings
                listings = soup.find_all('div', class_='listing-row')
                
                for listing in listings:
                    try:
                        domain_data = self._parse_auction_listing(listing)
                        if domain_data:
                            domains.append(domain_data)
                    except Exception as e:
                        errors.append(f"Error parsing auction: {str(e)}")
                        
            else:
                errors.append(f"Failed to fetch auctions: HTTP {response.status_code}")
                
        except Exception as e:
            errors.append(f"Scraping failed: {str(e)}")
        
        return ScrapingResult(
            success=len(domains) > 0,
            data={'auctions': domains},
            source='godaddy.auctions',
            scraped_at=datetime.now(),
            errors=errors,
            total_items=len(domains)
        )
    
    def _parse_auction_listing(self, listing) -> Optional[Dict[str, Any]]:
        """Parse individual auction listing."""
        try:
            domain_elem = listing.find('a', class_='domain-name')
            domain = domain_elem.get_text(strip=True) if domain_elem else ""
            
            current_bid_elem = listing.find('span', class_='current-bid')
            current_bid = self._extract_number(self._extract_text_safely(current_bid_elem))
            
            time_left_elem = listing.find('span', class_='time-left')
            time_left = self._extract_text_safely(time_left_elem)
            
            return {
                'domain': domain,
                'current_bid': current_bid,
                'time_left': time_left,
                'source': 'godaddy.auctions',
                'auction_url': domain_elem.get('href') if domain_elem else "",
                'scraped_at': datetime.now().isoformat()
            }
            
        except Exception:
            return None

class NameJetScraper(BaseScraper):
    """Scraper for NameJet expired domains."""
    
    BASE_URL = "https://www.namejet.com"
    
    def scrape_expiring_domains(self, days_ahead: int = 7) -> ScrapingResult:
        """Scrape domains expiring in the next N days."""
        domains = []
        errors = []
        
        try:
            url = f"{self.BASE_URL}/pages/expiring-domain-auctions/"
            response = self.session.get(url, headers=self._get_headers())
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                domain_table = soup.find('table', class_='domain-list')
                
                if domain_table:
                    rows = domain_table.find_all('tr')[1:]  # Skip header
                    
                    for row in rows:
                        try:
                            domain_data = self._parse_namejet_row(row)
                            if domain_data:
                                domains.append(domain_data)
                        except Exception as e:
                            errors.append(f"Error parsing NameJet row: {str(e)}")
                            
            else:
                errors.append(f"Failed to fetch NameJet data: HTTP {response.status_code}")
                
        except Exception as e:
            errors.append(f"NameJet scraping failed: {str(e)}")
        
        return ScrapingResult(
            success=len(domains) > 0,
            data={'expiring_domains': domains},
            source='namejet.com',
            scraped_at=datetime.now(),
            errors=errors,
            total_items=len(domains)
        )
    
    def _parse_namejet_row(self, row) -> Optional[Dict[str, Any]]:
        """Parse NameJet domain row."""
        try:
            cells = row.find_all('td')
            if len(cells) < 4:
                return None
                
            domain = self._extract_text_safely(cells[0])
            bid_count = self._extract_number(self._extract_text_safely(cells[1]))
            current_bid = self._extract_number(self._extract_text_safely(cells[2]))
            end_time = self._extract_text_safely(cells[3])
            
            return {
                'domain': domain,
                'bid_count': bid_count,
                'current_bid': current_bid,
                'end_time': end_time,
                'source': 'namejet.com',
                'scraped_at': datetime.now().isoformat()
            }
            
        except Exception:
            return None

class DomainMarketplaceScraper(BaseScraper):
    """Generic marketplace scraper for various platforms."""
    
    def scrape_sedo(self, keyword: str, max_price: float = 1000) -> ScrapingResult:
        """Scrape Sedo marketplace."""
        domains = []
        errors = []
        
        try:
            # Sedo search
            params = {
                'search': keyword,
                'pricemax': max_price,
                'currency': 'USD'
            }
            
            url = "https://sedo.com/search/"
            response = self.session.get(url, params=params, headers=self._get_headers())
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                listings = soup.find_all('div', class_='domain-listing')
                
                for listing in listings:
                    try:
                        domain_elem = listing.find('a', class_='domain-link')
                        domain = domain_elem.get_text(strip=True) if domain_elem else ""
                        
                        price_elem = listing.find('span', class_='price')
                        price = self._extract_number(self._extract_text_safely(price_elem))
                        
                        if domain and price <= max_price:
                            domains.append({
                                'domain': domain,
                                'price': price,
                                'source': 'sedo.com',
                                'listing_url': domain_elem.get('href') if domain_elem else "",
                                'scraped_at': datetime.now().isoformat()
                            })
                            
                    except Exception as e:
                        errors.append(f"Error parsing Sedo listing: {str(e)}")
                        
            else:
                errors.append(f"Failed to fetch Sedo data: HTTP {response.status_code}")
                
        except Exception as e:
            errors.append(f"Sedo scraping failed: {str(e)}")
        
        return ScrapingResult(
            success=len(domains) > 0,
            data={'domains': domains},
            source='sedo.com',
            scraped_at=datetime.now(),
            errors=errors,
            total_items=len(domains)
        )

class BrowserAutomationAgent:
    """Browser automation for complex interactions."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.headless = config.get('headless', True)
        self.driver = None
        
    def _setup_driver(self) -> webdriver.Chrome:
        """Setup undetected Chrome driver."""
        options = uc.ChromeOptions()
        
        if self.headless:
            options.add_argument('--headless')
            
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        driver = uc.Chrome(options=options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        return driver
    
    def __enter__(self):
        self.driver = self._setup_driver()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.driver:
            self.driver.quit()
    
    def scrape_flippa_listings(self, niche: str) -> ScrapingResult:
        """Scrape Flippa for market research."""
        listings = []
        errors = []
        
        try:
            search_url = f"https://flippa.com/search?filter_category=website&q={niche}"
            self.driver.get(search_url)
            
            # Wait for listings to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "listing-item"))
            )
            
            # Scroll to load more listings
            for _ in range(3):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
            
            # Extract listings
            listing_elements = self.driver.find_elements(By.CLASS_NAME, "listing-item")
            
            for element in listing_elements:
                try:
                    title_elem = element.find_element(By.CLASS_NAME, "listing-title")
                    title = title_elem.text.strip()
                    
                    price_elem = element.find_element(By.CLASS_NAME, "listing-price")
                    price_text = price_elem.text.strip()
                    price = self._extract_price(price_text)
                    
                    revenue_elem = element.find_element(By.CLASS_NAME, "listing-revenue")
                    revenue_text = revenue_elem.text.strip() if revenue_elem else ""
                    revenue = self._extract_price(revenue_text)
                    
                    link = title_elem.get_attribute('href')
                    
                    listings.append({
                        'title': title,
                        'asking_price': price,
                        'monthly_revenue': revenue,
                        'url': link,
                        'source': 'flippa.com',
                        'scraped_at': datetime.now().isoformat()
                    })
                    
                except Exception as e:
                    errors.append(f"Error extracting listing: {str(e)}")
                    
        except Exception as e:
            errors.append(f"Flippa scraping failed: {str(e)}")
        
        return ScrapingResult(
            success=len(listings) > 0,
            data={'listings': listings},
            source='flippa.com',
            scraped_at=datetime.now(),
            errors=errors,
            total_items=len(listings)
        )
    
    def _extract_price(self, text: str) -> float:
        """Extract price from text."""
        price_match = re.search(r'\$?([\d,]+(?:\.\d{2})?)', text.replace(',', ''))
        return float(price_match.group(1)) if price_match else 0.0

class SocialMediaScrapingAgent(BaseScraper):
    """Scraper for social media platforms and forums."""
    
    def scrape_domain_discussions(self, platform: str, keywords: List[str]) -> ScrapingResult:
        """Scrape domain-related discussions from various platforms."""
        if platform.lower() == 'reddit':
            return self._scrape_reddit_domains(keywords)
        elif platform.lower() == 'twitter':
            return self._scrape_twitter_domains(keywords)
        else:
            return ScrapingResult(
                success=False,
                data={},
                source=platform,
                scraped_at=datetime.now(),
                errors=[f"Platform {platform} not supported"],
                total_items=0
            )
    
    def _scrape_reddit_domains(self, keywords: List[str]) -> ScrapingResult:
        """Scrape Reddit for domain discussions."""
        posts = []
        errors = []
        
        try:
            for keyword in keywords:
                self._respect_rate_limit()
                
                # Use Reddit JSON API
                subreddits = ['Domains', 'Entrepreneur', 'investing', 'SideProject']
                
                for subreddit in subreddits:
                    try:
                        url = f"https://www.reddit.com/r/{subreddit}/search.json"
                        params = {
                            'q': keyword,
                            'sort': 'relevance',
                            'limit': 25,
                            'restrict_sr': 1
                        }
                        
                        response = self.session.get(url, params=params, headers=self._get_headers())
                        
                        if response.status_code == 200:
                            data = response.json()
                            
                            for post in data.get('data', {}).get('children', []):
                                post_data = post.get('data', {})
                                
                                posts.append({
                                    'title': post_data.get('title', ''),
                                    'selftext': post_data.get('selftext', ''),
                                    'score': post_data.get('score', 0),
                                    'num_comments': post_data.get('num_comments', 0),
                                    'subreddit': subreddit,
                                    'url': f"https://reddit.com{post_data.get('permalink', '')}",
                                    'created_utc': post_data.get('created_utc', 0),
                                    'keyword': keyword
                                })
                                
                        else:
                            errors.append(f"Failed to fetch r/{subreddit}: HTTP {response.status_code}")
                            
                    except Exception as e:
                        errors.append(f"Error scraping r/{subreddit}: {str(e)}")
                        
        except Exception as e:
            errors.append(f"Reddit scraping failed: {str(e)}")
        
        return ScrapingResult(
            success=len(posts) > 0,
            data={'posts': posts},
            source='reddit.com',
            scraped_at=datetime.now(),
            errors=errors,
            total_items=len(posts)
        )

class UniversalScrapingOrchestrator:
    """Orchestrates scraping across multiple platforms."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.scrapers = {
            'expireddomains': ExpiredDomainsNetScraper(config),
            'godaddy': GoDaddyAuctionsScraper(config),
            'namejet': NameJetScraper(config),
            'marketplace': DomainMarketplaceScraper(config),
            'social': SocialMediaScrapingAgent(config)
        }
    
    def comprehensive_domain_search(self, 
                                  niche: str,
                                  budget: float = 500,
                                  include_social: bool = True) -> Dict[str, Any]:
        """Perform comprehensive search across all platforms."""
        results = {}
        
        # Scrape expired domains
        try:
            expired_result = self.scrapers['expireddomains'].scrape_expired_domains(
                max_price=budget
            )
            results['expired_domains'] = expired_result
        except Exception as e:
            results['expired_domains'] = ScrapingResult(
                success=False, data={}, source='expireddomains.net',
                scraped_at=datetime.now(), errors=[str(e)], total_items=0
            )
        
        # Scrape auctions
        try:
            auction_result = self.scrapers['godaddy'].scrape_auctions(max_price=budget)
            results['auctions'] = auction_result
        except Exception as e:
            results['auctions'] = ScrapingResult(
                success=False, data={}, source='godaddy.auctions',
                scraped_at=datetime.now(), errors=[str(e)], total_items=0
            )
        
        # Scrape marketplace
        try:
            marketplace_result = self.scrapers['marketplace'].scrape_sedo(
                keyword=niche, max_price=budget
            )
            results['marketplace'] = marketplace_result
        except Exception as e:
            results['marketplace'] = ScrapingResult(
                success=False, data={}, source='sedo.com',
                scraped_at=datetime.now(), errors=[str(e)], total_items=0
            )
        
        # Social media research
        if include_social:
            try:
                social_result = self.scrapers['social'].scrape_domain_discussions(
                    'reddit', [niche, f'{niche} domain', f'{niche} website']
                )
                results['social_intelligence'] = social_result
            except Exception as e:
                results['social_intelligence'] = ScrapingResult(
                    success=False, data={}, source='reddit.com',
                    scraped_at=datetime.now(), errors=[str(e)], total_items=0
                )
        
        # Browser automation for complex sites
        try:
            with BrowserAutomationAgent(self.config) as browser:
                flippa_result = browser.scrape_flippa_listings(niche)
                results['flippa_research'] = flippa_result
        except Exception as e:
            results['flippa_research'] = ScrapingResult(
                success=False, data={}, source='flippa.com',
                scraped_at=datetime.now(), errors=[str(e)], total_items=0
            )
        
        return {
            'niche': niche,
            'budget': budget,
            'search_completed_at': datetime.now().isoformat(),
            'results': results,
            'summary': self._generate_search_summary(results)
        }
    
    def _generate_search_summary(self, results: Dict[str, ScrapingResult]) -> Dict[str, Any]:
        """Generate summary of search results."""
        total_domains = 0
        successful_sources = 0
        all_errors = []
        
        for source, result in results.items():
            if result.success:
                successful_sources += 1
                total_domains += result.total_items
            else:
                all_errors.extend(result.errors)
        
        return {
            'total_domains_found': total_domains,
            'successful_sources': successful_sources,
            'total_sources': len(results),
            'success_rate': successful_sources / len(results) if results else 0,
            'total_errors': len(all_errors),
            'sources_searched': list(results.keys())
        }