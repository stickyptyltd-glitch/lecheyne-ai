# app/core/outreach_agents.py
"""
Social media automation and email outreach agents.
Handles promotion, networking, and lead generation without APIs.
"""

from __future__ import annotations
import time
import random
import smtplib
import imaplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
import re
from urllib.parse import urljoin

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import undetected_chromedriver as uc
from fake_useragent import UserAgent
import requests
from bs4 import BeautifulSoup

@dataclass
class SocialMediaPost:
    """Configuration for social media post."""
    content: str
    hashtags: List[str]
    mentions: List[str] = None
    media_urls: List[str] = None
    schedule_time: Optional[datetime] = None
    platforms: List[str] = None

@dataclass
class EmailCampaign:
    """Configuration for email campaign."""
    subject: str
    html_content: str
    text_content: str
    recipients: List[str]
    sender_name: str
    reply_to: str
    attachments: List[str] = None
    schedule_time: Optional[datetime] = None

@dataclass
class OutreachResult:
    """Result of outreach action."""
    success: bool
    platform: str
    action_type: str
    target: str
    message: str
    timestamp: datetime
    response_data: Dict[str, Any]
    errors: List[str]

class BaseOutreachAgent:
    """Base class for outreach automation."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.driver = None
        self.ua = UserAgent()
        
    def _setup_driver(self, platform: str) -> webdriver.Chrome:
        """Setup browser for platform."""
        options = uc.ChromeOptions()
        
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument(f'--user-agent={self.ua.random}')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        if self.config.get('headless', False):
            options.add_argument('--headless')
            
        # Platform-specific settings
        if platform == 'twitter':
            options.add_argument('--disable-web-security')
            options.add_argument('--allow-running-insecure-content')
            
        driver = uc.Chrome(options=options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        driver.set_window_size(1366, 768)
        
        return driver
    
    def _human_like_delay(self, min_seconds: float = 1.0, max_seconds: float = 3.0):
        """Add human-like delays."""
        time.sleep(random.uniform(min_seconds, max_seconds))
    
    def _type_like_human(self, element, text: str):
        """Type text with human-like timing."""
        element.clear()
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.05, 0.2))

class TwitterAgent(BaseOutreachAgent):
    """Twitter automation agent."""
    
    BASE_URL = "https://twitter.com"
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.logged_in = False
        
    def login(self, username: str, password: str) -> bool:
        """Login to Twitter account."""
        try:
            self.driver = self._setup_driver('twitter')
            self.driver.get(f"{self.BASE_URL}/login")
            
            # Wait for login form
            username_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[autocomplete='username']"))
            )
            
            self._type_like_human(username_field, username)
            self._human_like_delay()
            
            # Click next
            next_button = self.driver.find_element(By.XPATH, "//span[text()='Next']/..")
            next_button.click()
            
            # Wait for password field
            password_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='password']"))
            )
            
            self._type_like_human(password_field, password)
            self._human_like_delay()
            
            # Login
            login_button = self.driver.find_element(By.XPATH, "//span[text()='Log in']/..")
            login_button.click()
            
            # Wait for home page
            WebDriverWait(self.driver, 15).until(
                lambda driver: "home" in driver.current_url
            )
            
            self.logged_in = True
            return True
            
        except Exception as e:
            print(f"Twitter login failed: {str(e)}")
            return False
    
    def post_tweet(self, content: str, hashtags: List[str] = None) -> OutreachResult:
        """Post a tweet with content and hashtags."""
        errors = []
        
        try:
            if not self.logged_in:
                errors.append("Not logged in to Twitter")
                return self._create_result(False, "post_tweet", "twitter", content, {}, errors)
            
            # Navigate to home
            self.driver.get(f"{self.BASE_URL}/home")
            
            # Wait for tweet compose box
            tweet_box = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='tweetTextarea_0']"))
            )
            
            # Prepare tweet content
            full_content = content
            if hashtags:
                hashtag_str = " ".join([f"#{tag}" for tag in hashtags])
                full_content = f"{content}\n\n{hashtag_str}"
            
            # Type tweet
            tweet_box.click()
            self._human_like_delay(0.5, 1.0)
            self._type_like_human(tweet_box, full_content)
            
            self._human_like_delay(2, 4)
            
            # Post tweet
            tweet_button = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='tweetButton']")
            tweet_button.click()
            
            # Wait for success
            self._human_like_delay(3, 5)
            
            return self._create_result(
                True, "post_tweet", "twitter", content,
                {"hashtags": hashtags, "full_content": full_content},
                errors
            )
            
        except Exception as e:
            errors.append(f"Failed to post tweet: {str(e)}")
            return self._create_result(False, "post_tweet", "twitter", content, {}, errors)
    
    def search_and_engage(self, keywords: List[str], engagement_types: List[str] = None) -> List[OutreachResult]:
        """Search for tweets and engage (like, retweet, reply)."""
        engagement_types = engagement_types or ['like', 'retweet']
        results = []
        
        for keyword in keywords:
            try:
                # Search for keyword
                search_url = f"{self.BASE_URL}/search?q={keyword}&src=typed_query&f=live"
                self.driver.get(search_url)
                
                # Wait for results
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='tweet']"))
                )
                
                # Get tweets
                tweets = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tweet']")[:5]  # Limit to 5 tweets
                
                for tweet in tweets:
                    try:
                        # Scroll to tweet
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", tweet)
                        self._human_like_delay(1, 2)
                        
                        # Get tweet text for reference
                        tweet_text = tweet.text[:100] + "..." if len(tweet.text) > 100 else tweet.text
                        
                        for engagement_type in engagement_types:
                            if engagement_type == 'like':
                                like_button = tweet.find_element(By.CSS_SELECTOR, "[data-testid='like']")
                                like_button.click()
                                
                                results.append(self._create_result(
                                    True, "like_tweet", "twitter", tweet_text,
                                    {"keyword": keyword, "engagement": "like"},
                                    []
                                ))
                                
                            elif engagement_type == 'retweet':
                                retweet_button = tweet.find_element(By.CSS_SELECTOR, "[data-testid='retweet']")
                                retweet_button.click()
                                self._human_like_delay(0.5, 1.0)
                                
                                # Confirm retweet
                                confirm_button = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='retweetConfirm']")
                                confirm_button.click()
                                
                                results.append(self._create_result(
                                    True, "retweet", "twitter", tweet_text,
                                    {"keyword": keyword, "engagement": "retweet"},
                                    []
                                ))
                        
                        # Delay between engagements
                        self._human_like_delay(3, 8)
                        
                    except Exception as e:
                        results.append(self._create_result(
                            False, "engage_tweet", "twitter", "",
                            {"keyword": keyword, "error": str(e)},
                            [str(e)]
                        ))
                        
            except Exception as e:
                results.append(self._create_result(
                    False, "search_engage", "twitter", keyword,
                    {"error": str(e)},
                    [str(e)]
                ))
        
        return results
    
    def follow_users_by_keyword(self, keywords: List[str], max_follows: int = 10) -> List[OutreachResult]:
        """Follow users based on keyword searches."""
        results = []
        follows_count = 0
        
        for keyword in keywords:
            if follows_count >= max_follows:
                break
                
            try:
                # Search for users
                search_url = f"{self.BASE_URL}/search?q={keyword}&src=typed_query&f=user"
                self.driver.get(search_url)
                
                # Wait for user results
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='UserCell']"))
                )
                
                # Get user cells
                users = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='UserCell']")[:5]
                
                for user_cell in users:
                    if follows_count >= max_follows:
                        break
                        
                    try:
                        # Get username
                        username_elem = user_cell.find_element(By.CSS_SELECTOR, "[data-testid='UserName']")
                        username = username_elem.text
                        
                        # Find follow button
                        follow_button = user_cell.find_element(By.XPATH, ".//span[text()='Follow']/..")
                        follow_button.click()
                        
                        follows_count += 1
                        
                        results.append(self._create_result(
                            True, "follow_user", "twitter", username,
                            {"keyword": keyword, "follows_count": follows_count},
                            []
                        ))
                        
                        # Delay between follows
                        self._human_like_delay(5, 15)
                        
                    except Exception as e:
                        results.append(self._create_result(
                            False, "follow_user", "twitter", "",
                            {"keyword": keyword, "error": str(e)},
                            [str(e)]
                        ))
                        
            except Exception as e:
                results.append(self._create_result(
                    False, "follow_search", "twitter", keyword,
                    {"error": str(e)},
                    [str(e)]
                ))
        
        return results
    
    def _create_result(self, success: bool, action_type: str, platform: str, 
                      target: str, response_data: Dict[str, Any], 
                      errors: List[str]) -> OutreachResult:
        """Create standardized result."""
        return OutreachResult(
            success=success,
            platform=platform,
            action_type=action_type,
            target=target,
            message="",
            timestamp=datetime.now(),
            response_data=response_data,
            errors=errors
        )

class LinkedInAgent(BaseOutreachAgent):
    """LinkedIn automation agent."""
    
    BASE_URL = "https://www.linkedin.com"
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.logged_in = False
    
    def login(self, username: str, password: str) -> bool:
        """Login to LinkedIn account."""
        try:
            self.driver = self._setup_driver('linkedin')
            self.driver.get(f"{self.BASE_URL}/login")
            
            # Wait for login form
            username_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            
            password_field = self.driver.find_element(By.ID, "password")
            
            self._type_like_human(username_field, username)
            self._human_like_delay()
            self._type_like_human(password_field, password)
            
            # Submit
            login_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            login_button.click()
            
            # Wait for feed or handle 2FA
            WebDriverWait(self.driver, 20).until(
                lambda driver: "feed" in driver.current_url or "challenge" in driver.current_url
            )
            
            # If challenge page, wait for manual intervention
            if "challenge" in self.driver.current_url:
                print("LinkedIn requires verification. Please complete manually...")
                time.sleep(60)  # Give time for manual completion
            
            self.logged_in = True
            return True
            
        except Exception as e:
            print(f"LinkedIn login failed: {str(e)}")
            return False
    
    def send_connection_requests(self, search_keywords: List[str], 
                                message_template: str, max_requests: int = 10) -> List[OutreachResult]:
        """Send connection requests to people based on search."""
        results = []
        requests_sent = 0
        
        for keyword in search_keywords:
            if requests_sent >= max_requests:
                break
                
            try:
                # Search for people
                search_url = f"{self.BASE_URL}/search/results/people/?keywords={keyword}"
                self.driver.get(search_url)
                
                # Wait for results
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".search-result"))
                )
                
                # Get search results
                search_results = self.driver.find_elements(By.CSS_SELECTOR, ".search-result")[:5]
                
                for result in search_results:
                    if requests_sent >= max_requests:
                        break
                        
                    try:
                        # Get name
                        name_elem = result.find_element(By.CSS_SELECTOR, ".search-result__result-link")
                        name = name_elem.text.strip()
                        
                        # Find connect button
                        connect_button = result.find_element(By.XPATH, ".//span[text()='Connect']/..")
                        connect_button.click()
                        
                        # Wait for modal
                        WebDriverWait(self.driver, 5).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, ".send-invite"))
                        )
                        
                        # Add note if possible
                        note_button = self.driver.find_elements(By.CSS_SELECTOR, ".connect-button-send-invite__add-note")
                        if note_button:
                            note_button[0].click()
                            
                            message_box = self.driver.find_element(By.CSS_SELECTOR, ".connect-button-send-invite__custom-message")
                            personalized_message = message_template.replace("{name}", name.split()[0])
                            self._type_like_human(message_box, personalized_message)
                        
                        # Send invitation
                        send_button = self.driver.find_element(By.CSS_SELECTOR, ".connect-button-send-invite__send-button")
                        send_button.click()
                        
                        requests_sent += 1
                        
                        results.append(self._create_result(
                            True, "connection_request", "linkedin", name,
                            {"keyword": keyword, "message": message_template},
                            []
                        ))
                        
                        # Delay between requests
                        self._human_like_delay(10, 20)
                        
                    except Exception as e:
                        results.append(self._create_result(
                            False, "connection_request", "linkedin", "",
                            {"keyword": keyword, "error": str(e)},
                            [str(e)]
                        ))
                        
            except Exception as e:
                results.append(self._create_result(
                    False, "connection_search", "linkedin", keyword,
                    {"error": str(e)},
                    [str(e)]
                ))
        
        return results
    
    def _create_result(self, success: bool, action_type: str, platform: str, 
                      target: str, response_data: Dict[str, Any], 
                      errors: List[str]) -> OutreachResult:
        """Create standardized result."""
        return OutreachResult(
            success=success,
            platform=platform,
            action_type=action_type,
            target=target,
            message="",
            timestamp=datetime.now(),
            response_data=response_data,
            errors=errors
        )

class EmailAgent:
    """Email automation agent for outreach campaigns."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.smtp_config = config.get('smtp', {})
        self.imap_config = config.get('imap', {})
        
    def send_bulk_email(self, campaign: EmailCampaign) -> List[OutreachResult]:
        """Send bulk email campaign."""
        results = []
        
        try:
            # Setup SMTP connection
            smtp_server = smtplib.SMTP(self.smtp_config['server'], self.smtp_config['port'])
            smtp_server.starttls()
            smtp_server.login(self.smtp_config['username'], self.smtp_config['password'])
            
            for recipient in campaign.recipients:
                try:
                    # Create message
                    msg = MIMEMultipart('alternative')
                    msg['Subject'] = campaign.subject
                    msg['From'] = f"{campaign.sender_name} <{self.smtp_config['username']}>"
                    msg['To'] = recipient
                    msg['Reply-To'] = campaign.reply_to
                    
                    # Add text and HTML parts
                    text_part = MIMEText(campaign.text_content, 'plain')
                    html_part = MIMEText(campaign.html_content, 'html')
                    
                    msg.attach(text_part)
                    msg.attach(html_part)
                    
                    # Add attachments if any
                    if campaign.attachments:
                        for attachment_path in campaign.attachments:
                            try:
                                with open(attachment_path, 'rb') as attachment:
                                    part = MIMEBase('application', 'octet-stream')
                                    part.set_payload(attachment.read())
                                    encoders.encode_base64(part)
                                    part.add_header(
                                        'Content-Disposition',
                                        f'attachment; filename= {attachment_path.split("/")[-1]}'
                                    )
                                    msg.attach(part)
                            except Exception as e:
                                print(f"Failed to attach {attachment_path}: {e}")
                    
                    # Send email
                    smtp_server.send_message(msg)
                    
                    results.append(OutreachResult(
                        success=True,
                        platform="email",
                        action_type="send_email",
                        target=recipient,
                        message=campaign.subject,
                        timestamp=datetime.now(),
                        response_data={"subject": campaign.subject},
                        errors=[]
                    ))
                    
                    # Delay between sends
                    time.sleep(random.uniform(2, 5))
                    
                except Exception as e:
                    results.append(OutreachResult(
                        success=False,
                        platform="email",
                        action_type="send_email",
                        target=recipient,
                        message=campaign.subject,
                        timestamp=datetime.now(),
                        response_data={},
                        errors=[str(e)]
                    ))
            
            smtp_server.quit()
            
        except Exception as e:
            # If SMTP connection fails, mark all as failed
            for recipient in campaign.recipients:
                results.append(OutreachResult(
                    success=False,
                    platform="email",
                    action_type="send_email",
                    target=recipient,
                    message=campaign.subject,
                    timestamp=datetime.now(),
                    response_data={},
                    errors=[f"SMTP connection failed: {str(e)}"]
                ))
        
        return results
    
    def check_responses(self) -> List[Dict[str, Any]]:
        """Check for email responses."""
        responses = []
        
        try:
            # Connect to IMAP server
            imap_server = imaplib.IMAP4_SSL(self.imap_config['server'])
            imap_server.login(self.imap_config['username'], self.imap_config['password'])
            imap_server.select('INBOX')
            
            # Search for unread emails
            status, messages = imap_server.search(None, 'UNSEEN')
            
            for msg_id in messages[0].split():
                status, msg_data = imap_server.fetch(msg_id, '(RFC822)')
                
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])
                        
                        responses.append({
                            'from': msg['From'],
                            'subject': msg['Subject'],
                            'date': msg['Date'],
                            'message_id': msg['Message-ID'],
                            'body': self._extract_email_body(msg)
                        })
            
            imap_server.close()
            imap_server.logout()
            
        except Exception as e:
            print(f"Failed to check responses: {str(e)}")
        
        return responses
    
    def _extract_email_body(self, msg) -> str:
        """Extract body text from email message."""
        body = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                if content_type == "text/plain":
                    body = part.get_payload(decode=True).decode('utf-8')
                    break
        else:
            body = msg.get_payload(decode=True).decode('utf-8')
        
        return body

class OutreachOrchestrator:
    """Orchestrates outreach across multiple platforms."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.agents = {}
        self.credentials = config.get('credentials', {})
        
    def initialize_agents(self) -> Dict[str, bool]:
        """Initialize and login to all configured platforms."""
        results = {}
        
        # Initialize Twitter
        if 'twitter' in self.credentials:
            try:
                twitter_agent = TwitterAgent(self.config)
                creds = self.credentials['twitter']
                login_success = twitter_agent.login(creds['username'], creds['password'])
                
                if login_success:
                    self.agents['twitter'] = twitter_agent
                    results['twitter'] = True
                else:
                    results['twitter'] = False
                    
            except Exception as e:
                print(f"Failed to initialize Twitter: {str(e)}")
                results['twitter'] = False
        
        # Initialize LinkedIn
        if 'linkedin' in self.credentials:
            try:
                linkedin_agent = LinkedInAgent(self.config)
                creds = self.credentials['linkedin']
                login_success = linkedin_agent.login(creds['username'], creds['password'])
                
                if login_success:
                    self.agents['linkedin'] = linkedin_agent
                    results['linkedin'] = True
                else:
                    results['linkedin'] = False
                    
            except Exception as e:
                print(f"Failed to initialize LinkedIn: {str(e)}")
                results['linkedin'] = False
        
        # Initialize Email
        if 'email' in self.config:
            try:
                email_agent = EmailAgent(self.config['email'])
                self.agents['email'] = email_agent
                results['email'] = True
            except Exception as e:
                print(f"Failed to initialize Email: {str(e)}")
                results['email'] = False
        
        return results
    
    def run_social_media_campaign(self, niche: str, domains: List[str]) -> List[OutreachResult]:
        """Run coordinated social media campaign."""
        all_results = []
        
        # Prepare content
        tweets = [
            f"Just discovered some amazing {niche} domains! Perfect for entrepreneurs looking to build in this space. #domains #{niche} #entrepreneur",
            f"Quality {niche} domains with great SEO potential. Check out our latest finds! #SEO #domains #{niche}",
            f"Building a {niche} business? Start with the right domain name. We have some excellent options available. #{niche} #startup"
        ]
        
        # Twitter campaign
        if 'twitter' in self.agents:
            twitter_agent = self.agents['twitter']
            
            # Post promotional tweets
            for tweet in tweets:
                result = twitter_agent.post_tweet(tweet, [niche, "domains", "entrepreneur"])
                all_results.append(result)
                time.sleep(random.uniform(1800, 3600))  # 30-60 min between tweets
            
            # Engage with related content
            engagement_results = twitter_agent.search_and_engage(
                [f"{niche} domain", f"{niche} startup", f"{niche} entrepreneur"],
                ['like', 'retweet']
            )
            all_results.extend(engagement_results)
            
            # Follow relevant users
            follow_results = twitter_agent.follow_users_by_keyword(
                [f"{niche} entrepreneur", f"{niche} startup"],
                max_follows=20
            )
            all_results.extend(follow_results)
        
        # LinkedIn campaign
        if 'linkedin' in self.agents:
            linkedin_agent = self.agents['linkedin']
            
            # Send connection requests
            connection_message = f"Hi {{name}}, I noticed your work in {niche}. I help entrepreneurs find premium domains for their ventures. Would love to connect and share some opportunities that might interest you!"
            
            connection_results = linkedin_agent.send_connection_requests(
                [f"{niche} entrepreneur", f"{niche} startup founder", f"{niche} business"],
                connection_message,
                max_requests=25
            )
            all_results.extend(connection_results)
        
        return all_results
    
    def send_domain_inquiry_emails(self, domains: List[Dict[str, Any]], 
                                  prospects: List[Dict[str, Any]]) -> List[OutreachResult]:
        """Send personalized domain inquiry emails."""
        results = []
        
        if 'email' not in self.agents:
            return results
        
        email_agent = self.agents['email']
        
        for domain_data in domains:
            domain = domain_data['domain']
            niche = domain_data.get('niche', 'business')
            price = domain_data.get('price', 500)
            
            # Filter prospects by niche if specified
            relevant_prospects = [
                p for p in prospects 
                if niche.lower() in p.get('interests', '').lower() or 
                niche.lower() in p.get('business_type', '').lower()
            ]
            
            if not relevant_prospects:
                relevant_prospects = prospects[:10]  # Fallback to first 10
            
            # Create personalized email
            subject = f"Premium {niche.title()} Domain Available - {domain}"
            
            html_content = f"""
            <html>
            <body>
                <h2>Premium Domain Opportunity: {domain}</h2>
                
                <p>Hi there,</p>
                
                <p>I hope this email finds you well. I wanted to reach out because I have a premium domain that would be perfect for a {niche} business like yours.</p>
                
                <h3>Domain: <strong>{domain}</strong></h3>
                
                <p>This domain offers several advantages:</p>
                <ul>
                    <li>Short, memorable, and brandable</li>
                    <li>Perfect for {niche} industry</li>
                    <li>Great SEO potential</li>
                    <li>Clean history with no penalties</li>
                </ul>
                
                <p>I'm asking ${price:,} for this domain, which represents excellent value given its potential.</p>
                
                <p>If you're interested or would like more details, please don't hesitate to reach out. I'm happy to provide additional information or discuss flexible payment options.</p>
                
                <p>Best regards,<br>
                Domain Investment Team</p>
                
                <p><small>This is a one-time outreach about a premium domain opportunity. Reply STOP to be removed from future communications.</small></p>
            </body>
            </html>
            """
            
            text_content = f"""
            Premium Domain Opportunity: {domain}
            
            Hi there,
            
            I hope this email finds you well. I wanted to reach out because I have a premium domain that would be perfect for a {niche} business like yours.
            
            Domain: {domain}
            
            This domain offers several advantages:
            - Short, memorable, and brandable
            - Perfect for {niche} industry
            - Great SEO potential
            - Clean history with no penalties
            
            I'm asking ${price:,} for this domain, which represents excellent value given its potential.
            
            If you're interested or would like more details, please don't hesitate to reach out. I'm happy to provide additional information or discuss flexible payment options.
            
            Best regards,
            Domain Investment Team
            
            This is a one-time outreach about a premium domain opportunity. Reply STOP to be removed from future communications.
            """
            
            campaign = EmailCampaign(
                subject=subject,
                html_content=html_content,
                text_content=text_content,
                recipients=[p['email'] for p in relevant_prospects],
                sender_name="Domain Investment Team",
                reply_to=self.config['email']['smtp']['username']
            )
            
            email_results = email_agent.send_bulk_email(campaign)
            results.extend(email_results)
            
            # Delay between domain campaigns
            time.sleep(random.uniform(300, 600))  # 5-10 minutes
        
        return results
    
    def cleanup(self):
        """Cleanup all agents."""
        for agent in self.agents.values():
            if hasattr(agent, 'driver') and agent.driver:
                agent.driver.quit()