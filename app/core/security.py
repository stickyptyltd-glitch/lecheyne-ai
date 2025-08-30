# app/core/security.py
"""
Advanced security features for domain reseller application.
Includes API key management, user permissions, audit logging, and security monitoring.
"""

import hashlib
import secrets
import hmac
import jwt
import bcrypt
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import logging
import ipaddress
from functools import wraps
import time
import redis
from flask import request, g, current_app
import re

class PermissionLevel(Enum):
    """User permission levels."""
    READ_ONLY = "read_only"
    STANDARD = "standard"
    PREMIUM = "premium"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"

class SecurityEventType(Enum):
    """Security event types for audit logging."""
    LOGIN_SUCCESS = "login_success"
    LOGIN_FAILURE = "login_failure"
    API_KEY_CREATED = "api_key_created"
    API_KEY_REVOKED = "api_key_revoked"
    PERMISSION_CHANGED = "permission_changed"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"
    DATA_ACCESS = "data_access"
    DATA_MODIFICATION = "data_modification"
    RATE_LIMIT_EXCEEDED = "rate_limit_exceeded"
    UNAUTHORIZED_ACCESS = "unauthorized_access"

@dataclass
class SecurityEvent:
    """Security event for audit logging."""
    event_type: SecurityEventType
    user_id: Optional[str]
    ip_address: str
    user_agent: str
    endpoint: Optional[str]
    details: Dict[str, Any]
    timestamp: datetime
    severity: str = "INFO"  # INFO, WARNING, ERROR, CRITICAL
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_type': self.event_type.value,
            'user_id': self.user_id,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'endpoint': self.endpoint,
            'details': self.details,
            'timestamp': self.timestamp.isoformat(),
            'severity': self.severity
        }

@dataclass
class APIKey:
    """API key data structure."""
    key_id: str
    key_hash: str
    user_id: str
    name: str
    permissions: List[str]
    created_at: datetime
    last_used: Optional[datetime]
    expires_at: Optional[datetime]
    is_active: bool
    rate_limit: int  # requests per minute
    
class SecurityManager:
    """Comprehensive security management system."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = self._setup_security_logging()
        self.redis_client = self._setup_redis()
        self.failed_attempts = {}  # In-memory for demo, use Redis in production
        
    def _setup_security_logging(self) -> logging.Logger:
        """Setup security-specific logging."""
        logger = logging.getLogger('security')
        logger.setLevel(logging.INFO)
        
        # Create security log formatter
        formatter = logging.Formatter(
            '%(asctime)s - SECURITY - %(levelname)s - %(message)s'
        )
        
        # Console handler for security events
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        return logger
    
    def _setup_redis(self):
        """Setup Redis connection for rate limiting and session management."""
        try:
            redis_config = self.config.get('redis', {})
            return redis.Redis(
                host=redis_config.get('host', 'localhost'),
                port=redis_config.get('port', 6379),
                db=redis_config.get('db', 0),
                decode_responses=True
            )
        except Exception:
            # Fallback to in-memory storage for development
            return None
    
    def generate_api_key(self, user_id: str, name: str, permissions: List[str], 
                        expires_days: Optional[int] = None, rate_limit: int = 1000) -> Tuple[str, APIKey]:
        """Generate a new API key for a user."""
        # Generate secure random key
        raw_key = secrets.token_urlsafe(32)
        key_id = secrets.token_hex(16)
        
        # Hash the key for storage
        key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
        
        # Create expiration date
        expires_at = None
        if expires_days:
            expires_at = datetime.utcnow() + timedelta(days=expires_days)
        
        # Create API key object
        api_key = APIKey(
            key_id=key_id,
            key_hash=key_hash,
            user_id=user_id,
            name=name,
            permissions=permissions,
            created_at=datetime.utcnow(),
            last_used=None,
            expires_at=expires_at,
            is_active=True,
            rate_limit=rate_limit
        )
        
        # Log security event
        self.log_security_event(SecurityEvent(
            event_type=SecurityEventType.API_KEY_CREATED,
            user_id=user_id,
            ip_address=self._get_client_ip(),
            user_agent=self._get_user_agent(),
            endpoint=None,
            details={'key_id': key_id, 'name': name, 'permissions': permissions},
            timestamp=datetime.utcnow()
        ))
        
        return f"dr_{key_id}_{raw_key}", api_key
    
    def validate_api_key(self, api_key: str) -> Optional[APIKey]:
        """Validate an API key and return associated data."""
        try:
            # Parse API key format: dr_{key_id}_{raw_key}
            if not api_key.startswith('dr_'):
                return None
            
            parts = api_key.split('_', 2)
            if len(parts) != 3:
                return None
            
            key_id = parts[1]
            raw_key = parts[2]
            
            # Hash the provided key
            key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
            
            # In a real implementation, this would query the database
            # For now, we'll simulate validation
            api_key_data = self._get_api_key_from_storage(key_id)
            
            if not api_key_data:
                return None
            
            # Verify hash matches
            if not hmac.compare_digest(api_key_data.key_hash, key_hash):
                return None
            
            # Check if key is active
            if not api_key_data.is_active:
                return None
            
            # Check expiration
            if api_key_data.expires_at and datetime.utcnow() > api_key_data.expires_at:
                return None
            
            # Update last used timestamp
            api_key_data.last_used = datetime.utcnow()
            
            return api_key_data
            
        except Exception as e:
            self.logger.error(f"API key validation error: {e}")
            return None
    
    def _get_api_key_from_storage(self, key_id: str) -> Optional[APIKey]:
        """Retrieve API key from storage (mock implementation)."""
        # In a real implementation, this would query the database
        # For demo purposes, return None
        return None
    
    def check_rate_limit(self, identifier: str, limit: int, window_seconds: int = 60) -> Tuple[bool, Dict[str, Any]]:
        """Check if request is within rate limits."""
        if not self.redis_client:
            # Fallback to in-memory rate limiting
            return self._check_rate_limit_memory(identifier, limit, window_seconds)
        
        try:
            current_time = int(time.time())
            window_start = current_time - window_seconds
            
            # Use Redis sorted set for sliding window rate limiting
            key = f"rate_limit:{identifier}"
            
            # Remove old entries
            self.redis_client.zremrangebyscore(key, 0, window_start)
            
            # Count current requests
            current_requests = self.redis_client.zcard(key)
            
            if current_requests >= limit:
                # Rate limit exceeded
                self.log_security_event(SecurityEvent(
                    event_type=SecurityEventType.RATE_LIMIT_EXCEEDED,
                    user_id=identifier,
                    ip_address=self._get_client_ip(),
                    user_agent=self._get_user_agent(),
                    endpoint=request.endpoint if request else None,
                    details={'limit': limit, 'current': current_requests},
                    timestamp=datetime.utcnow(),
                    severity="WARNING"
                ))
                
                return False, {
                    'allowed': False,
                    'limit': limit,
                    'current': current_requests,
                    'reset_time': current_time + window_seconds
                }
            
            # Add current request
            self.redis_client.zadd(key, {str(current_time): current_time})
            self.redis_client.expire(key, window_seconds)
            
            return True, {
                'allowed': True,
                'limit': limit,
                'current': current_requests + 1,
                'reset_time': current_time + window_seconds
            }
            
        except Exception as e:
            self.logger.error(f"Rate limiting error: {e}")
            # Allow request on error but provide proper structure
            return True, {
                'allowed': True,
                'limit': limit,
                'current': 0,
                'reset_time': int(time.time()) + window_seconds,
                'error': str(e)
            }
    
    def _check_rate_limit_memory(self, identifier: str, limit: int, window_seconds: int) -> Tuple[bool, Dict[str, Any]]:
        """Fallback in-memory rate limiting."""
        current_time = time.time()
        
        if identifier not in self.failed_attempts:
            self.failed_attempts[identifier] = []
        
        # Clean old attempts
        self.failed_attempts[identifier] = [
            timestamp for timestamp in self.failed_attempts[identifier]
            if current_time - timestamp < window_seconds
        ]
        
        current_count = len(self.failed_attempts[identifier])
        
        if current_count >= limit:
            return False, {
                'allowed': False,
                'limit': limit,
                'current': current_count,
                'reset_time': current_time + window_seconds
            }
        
        self.failed_attempts[identifier].append(current_time)
        
        return True, {
            'allowed': True,
            'limit': limit,
            'current': current_count + 1,
            'reset_time': current_time + window_seconds
        }
    
    def check_permissions(self, user_permissions: List[str], required_permission: str) -> bool:
        """Check if user has required permission."""
        # Admin and super admin have all permissions
        if PermissionLevel.ADMIN.value in user_permissions or PermissionLevel.SUPER_ADMIN.value in user_permissions:
            return True
        
        # Check specific permission
        return required_permission in user_permissions
    
    def validate_ip_whitelist(self, ip_address: str, whitelist: List[str]) -> bool:
        """Validate IP address against whitelist."""
        if not whitelist:
            return True  # No whitelist means all IPs allowed
        
        try:
            client_ip = ipaddress.ip_address(ip_address)
            
            for allowed_ip in whitelist:
                if '/' in allowed_ip:
                    # CIDR notation
                    if client_ip in ipaddress.ip_network(allowed_ip, strict=False):
                        return True
                else:
                    # Single IP
                    if client_ip == ipaddress.ip_address(allowed_ip):
                        return True
            
            return False
            
        except ValueError:
            # Invalid IP address
            return False
    
    def detect_suspicious_activity(self, user_id: str, activity_data: Dict[str, Any]) -> bool:
        """Detect suspicious activity patterns."""
        suspicious_indicators = []
        
        # Check for unusual access patterns
        if activity_data.get('requests_per_minute', 0) > 100:
            suspicious_indicators.append("high_request_rate")
        
        # Check for unusual IP addresses
        if self._is_suspicious_ip(activity_data.get('ip_address')):
            suspicious_indicators.append("suspicious_ip")
        
        # Check for unusual user agent
        if self._is_suspicious_user_agent(activity_data.get('user_agent')):
            suspicious_indicators.append("suspicious_user_agent")
        
        # Check for unusual access times
        if self._is_unusual_access_time(activity_data.get('timestamp')):
            suspicious_indicators.append("unusual_access_time")
        
        if suspicious_indicators:
            self.log_security_event(SecurityEvent(
                event_type=SecurityEventType.SUSPICIOUS_ACTIVITY,
                user_id=user_id,
                ip_address=activity_data.get('ip_address', ''),
                user_agent=activity_data.get('user_agent', ''),
                endpoint=activity_data.get('endpoint'),
                details={'indicators': suspicious_indicators, 'activity_data': activity_data},
                timestamp=datetime.utcnow(),
                severity="WARNING"
            ))
            
            return True
        
        return False
    
    def _is_suspicious_ip(self, ip_address: str) -> bool:
        """Check if IP address is suspicious."""
        if not ip_address:
            return True
        
        # Check against known malicious IP ranges (simplified)
        suspicious_ranges = [
            '10.0.0.0/8',    # Private networks shouldn't access public APIs
            '172.16.0.0/12',
            '192.168.0.0/16'
        ]
        
        try:
            client_ip = ipaddress.ip_address(ip_address)
            for suspicious_range in suspicious_ranges:
                if client_ip in ipaddress.ip_network(suspicious_range):
                    return True
        except ValueError:
            return True  # Invalid IP is suspicious
        
        return False
    
    def _is_suspicious_user_agent(self, user_agent: str) -> bool:
        """Check if user agent is suspicious."""
        if not user_agent:
            return True
        
        suspicious_patterns = [
            r'bot',
            r'crawler',
            r'spider',
            r'scraper',
            r'curl',
            r'wget',
            r'python-requests'
        ]
        
        user_agent_lower = user_agent.lower()
        for pattern in suspicious_patterns:
            if re.search(pattern, user_agent_lower):
                return True
        
        return False
    
    def _is_unusual_access_time(self, timestamp: datetime) -> bool:
        """Check if access time is unusual (outside business hours)."""
        if not timestamp:
            return False
        
        # Consider access outside 6 AM - 11 PM as unusual
        hour = timestamp.hour
        return hour < 6 or hour > 23
    
    def log_security_event(self, event: SecurityEvent):
        """Log security event for audit trail."""
        event_dict = event.to_dict()
        
        # Log to security logger
        if event.severity == "CRITICAL":
            self.logger.critical(f"Security Event: {event.event_type.value} - {event_dict}")
        elif event.severity == "ERROR":
            self.logger.error(f"Security Event: {event.event_type.value} - {event_dict}")
        elif event.severity == "WARNING":
            self.logger.warning(f"Security Event: {event.event_type.value} - {event_dict}")
        else:
            self.logger.info(f"Security Event: {event.event_type.value} - {event_dict}")
        
        # Store in database for audit trail (implementation would go here)
        self._store_security_event(event_dict)
    
    def _store_security_event(self, event_dict: Dict[str, Any]):
        """Store security event in database."""
        # In a real implementation, this would store in database
        pass
    
    def _get_client_ip(self) -> str:
        """Get client IP address from request."""
        if request:
            # Check for forwarded IP first
            forwarded_ip = request.headers.get('X-Forwarded-For')
            if forwarded_ip:
                return forwarded_ip.split(',')[0].strip()
            
            real_ip = request.headers.get('X-Real-IP')
            if real_ip:
                return real_ip
            
            return request.remote_addr or 'unknown'
        
        return 'unknown'
    
    def _get_user_agent(self) -> str:
        """Get user agent from request."""
        if request:
            return request.headers.get('User-Agent', 'unknown')
        return 'unknown'

def require_api_key(required_permission: str = None):
    """Decorator to require valid API key for endpoint access."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            security_manager = SecurityManager()
            
            # Get API key from header
            api_key = request.headers.get('X-API-Key')
            if not api_key:
                security_manager.log_security_event(SecurityEvent(
                    event_type=SecurityEventType.UNAUTHORIZED_ACCESS,
                    user_id=None,
                    ip_address=security_manager._get_client_ip(),
                    user_agent=security_manager._get_user_agent(),
                    endpoint=request.endpoint,
                    details={'reason': 'missing_api_key'},
                    timestamp=datetime.utcnow(),
                    severity="WARNING"
                ))
                return {'error': 'API key required'}, 401
            
            # Validate API key
            api_key_data = security_manager.validate_api_key(api_key)
            if not api_key_data:
                security_manager.log_security_event(SecurityEvent(
                    event_type=SecurityEventType.UNAUTHORIZED_ACCESS,
                    user_id=None,
                    ip_address=security_manager._get_client_ip(),
                    user_agent=security_manager._get_user_agent(),
                    endpoint=request.endpoint,
                    details={'reason': 'invalid_api_key'},
                    timestamp=datetime.utcnow(),
                    severity="WARNING"
                ))
                return {'error': 'Invalid API key'}, 401
            
            # Check rate limits
            rate_limit_ok, rate_info = security_manager.check_rate_limit(
                api_key_data.user_id, api_key_data.rate_limit
            )
            if not rate_limit_ok:
                return {'error': 'Rate limit exceeded', 'rate_limit_info': rate_info}, 429
            
            # Check permissions
            if required_permission and not security_manager.check_permissions(
                api_key_data.permissions, required_permission
            ):
                security_manager.log_security_event(SecurityEvent(
                    event_type=SecurityEventType.UNAUTHORIZED_ACCESS,
                    user_id=api_key_data.user_id,
                    ip_address=security_manager._get_client_ip(),
                    user_agent=security_manager._get_user_agent(),
                    endpoint=request.endpoint,
                    details={'reason': 'insufficient_permissions', 'required': required_permission},
                    timestamp=datetime.utcnow(),
                    severity="WARNING"
                ))
                return {'error': 'Insufficient permissions'}, 403
            
            # Store API key data in request context
            g.api_key_data = api_key_data
            g.security_manager = security_manager
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator

def require_permission(permission: str):
    """Decorator to require specific permission."""
    return require_api_key(permission)

# Global security manager instance
security_manager = SecurityManager()

class AdvancedThreatDetection:
    """Advanced threat detection and prevention system."""

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = logging.getLogger('security.threat_detection')
        self.threat_patterns = self._load_threat_patterns()
        self.anomaly_thresholds = self._load_anomaly_thresholds()
        self.blocked_ips = set()
        self.suspicious_activities = []

    def analyze_request_threat_level(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze incoming request for potential threats."""
        threat_score = 0.0
        threat_indicators = []

        # IP-based analysis
        ip_analysis = self._analyze_ip_reputation(request_data.get('ip_address'))
        threat_score += ip_analysis['threat_score']
        if ip_analysis['threats']:
            threat_indicators.extend(ip_analysis['threats'])

        # User agent analysis
        ua_analysis = self._analyze_user_agent(request_data.get('user_agent'))
        threat_score += ua_analysis['threat_score']
        if ua_analysis['threats']:
            threat_indicators.extend(ua_analysis['threats'])

        # Request pattern analysis
        pattern_analysis = self._analyze_request_patterns(request_data)
        threat_score += pattern_analysis['threat_score']
        if pattern_analysis['threats']:
            threat_indicators.extend(pattern_analysis['threats'])

        # Determine threat level
        if threat_score >= 0.8:
            threat_level = 'CRITICAL'
        elif threat_score >= 0.6:
            threat_level = 'HIGH'
        elif threat_score >= 0.4:
            threat_level = 'MEDIUM'
        elif threat_score >= 0.2:
            threat_level = 'LOW'
        else:
            threat_level = 'MINIMAL'

        return {
            'threat_level': threat_level,
            'threat_score': threat_score,
            'threat_indicators': threat_indicators,
            'recommended_action': self._get_recommended_action(threat_level),
            'analysis_timestamp': datetime.utcnow().isoformat()
        }

    def _analyze_ip_reputation(self, ip_address: str) -> Dict[str, Any]:
        """Analyze IP address reputation and threat indicators."""
        if not ip_address:
            return {'threat_score': 0.0, 'threats': []}

        threats = []
        threat_score = 0.0

        # Check if IP is in blocked list
        if ip_address in self.blocked_ips:
            threats.append('IP in blocked list')
            threat_score += 0.9

        # Check for known malicious IP patterns
        try:
            ip_obj = ipaddress.ip_address(ip_address)

            # Check for private/local IPs (suspicious for external services)
            if ip_obj.is_private and not self.config.get('allow_private_ips', False):
                threats.append('Private IP address')
                threat_score += 0.3

        except ValueError:
            threats.append('Invalid IP address format')
            threat_score += 0.4

        return {'threat_score': min(threat_score, 1.0), 'threats': threats}

    def _analyze_user_agent(self, user_agent: str) -> Dict[str, Any]:
        """Analyze user agent for suspicious patterns."""
        if not user_agent:
            return {'threat_score': 0.3, 'threats': ['Missing user agent']}

        threats = []
        threat_score = 0.0

        # Check for suspicious user agent patterns
        suspicious_patterns = [
            r'bot|crawler|spider|scraper',
            r'curl|wget|python|java',
            r'scanner|exploit|attack'
        ]

        for pattern in suspicious_patterns:
            if re.search(pattern, user_agent.lower()):
                threats.append(f'Suspicious user agent pattern: {pattern}')
                threat_score += 0.4

        return {'threat_score': min(threat_score, 1.0), 'threats': threats}

    def _analyze_request_patterns(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze request patterns for suspicious activity."""
        threats = []
        threat_score = 0.0

        # Check request frequency
        request_count = request_data.get('recent_request_count', 0)
        if request_count > 100:  # More than 100 requests recently
            threats.append('High request frequency')
            threat_score += 0.5

        return {'threat_score': min(threat_score, 1.0), 'threats': threats}

    def _get_recommended_action(self, threat_level: str) -> str:
        """Get recommended action based on threat level."""
        actions = {
            'CRITICAL': 'Block immediately and alert security team',
            'HIGH': 'Require additional authentication and monitor closely',
            'MEDIUM': 'Increase monitoring and log detailed activity',
            'LOW': 'Log activity and continue monitoring',
            'MINIMAL': 'Normal processing'
        }
        return actions.get(threat_level, 'Normal processing')

    def _load_threat_patterns(self) -> Dict[str, Any]:
        """Load threat patterns from configuration."""
        return {
            'sql_injection': [r"union\s+select", r"drop\s+table"],
            'xss': [r'<script', r'javascript:'],
            'path_traversal': [r'\.\./\.\.', r'%2e%2e%2f']
        }

    def _load_anomaly_thresholds(self) -> Dict[str, float]:
        """Load anomaly detection thresholds."""
        return {
            'max_requests_per_minute': 60,
            'max_failed_auth_attempts': 5,
            'max_endpoints_per_session': 20
        }
