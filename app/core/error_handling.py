# app/core/error_handling.py
"""
Comprehensive error handling and validation system for domain reseller application.
Provides robust error management, input validation, and graceful failure recovery.
"""

import logging
import traceback
import functools
from typing import Dict, Any, Optional, Callable, Union, List
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
import re
import validators
from flask import request, jsonify

class ErrorSeverity(Enum):
    """Error severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ErrorCategory(Enum):
    """Error categories for classification."""
    VALIDATION = "validation"
    BUSINESS_LOGIC = "business_logic"
    EXTERNAL_API = "external_api"
    DATABASE = "database"
    AUTHENTICATION = "authentication"
    AUTHORIZATION = "authorization"
    RATE_LIMIT = "rate_limit"
    SYSTEM = "system"

@dataclass
class ErrorContext:
    """Context information for errors."""
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    request_id: Optional[str] = None
    endpoint: Optional[str] = None
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()

class DomainResellerError(Exception):
    """Base exception class for domain reseller application."""
    
    def __init__(self, message: str, error_code: str = None, severity: ErrorSeverity = ErrorSeverity.MEDIUM,
                 category: ErrorCategory = ErrorCategory.SYSTEM, context: ErrorContext = None,
                 details: Dict[str, Any] = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code or self.__class__.__name__
        self.severity = severity
        self.category = category
        self.context = context or ErrorContext()
        self.details = details or {}
        self.timestamp = datetime.utcnow()

class ValidationError(DomainResellerError):
    """Raised when input validation fails."""
    
    def __init__(self, message: str, field: str = None, value: Any = None, **kwargs):
        super().__init__(message, category=ErrorCategory.VALIDATION, **kwargs)
        self.field = field
        self.value = value

class BusinessLogicError(DomainResellerError):
    """Raised when business logic constraints are violated."""
    
    def __init__(self, message: str, **kwargs):
        super().__init__(message, category=ErrorCategory.BUSINESS_LOGIC, **kwargs)

class ExternalAPIError(DomainResellerError):
    """Raised when external API calls fail."""
    
    def __init__(self, message: str, api_name: str = None, status_code: int = None, **kwargs):
        super().__init__(message, category=ErrorCategory.EXTERNAL_API, **kwargs)
        self.api_name = api_name
        self.status_code = status_code

class DatabaseError(DomainResellerError):
    """Raised when database operations fail."""
    
    def __init__(self, message: str, operation: str = None, **kwargs):
        super().__init__(message, category=ErrorCategory.DATABASE, **kwargs)
        self.operation = operation

class RateLimitError(DomainResellerError):
    """Raised when rate limits are exceeded."""
    
    def __init__(self, message: str, limit: int = None, window: int = None, **kwargs):
        super().__init__(message, category=ErrorCategory.RATE_LIMIT, **kwargs)
        self.limit = limit
        self.window = window

class ErrorHandler:
    """Centralized error handling and logging system."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = self._setup_logging()
        self.error_counts = {}
        
    def _setup_logging(self) -> logging.Logger:
        """Setup error logging."""
        logger = logging.getLogger('error_handler')
        logger.setLevel(logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        return logger
    
    def handle_error(self, error: Exception, context: ErrorContext = None) -> Dict[str, Any]:
        """Handle and log errors with appropriate response."""
        if isinstance(error, DomainResellerError):
            return self._handle_domain_reseller_error(error)
        else:
            return self._handle_unexpected_error(error, context)
    
    def _handle_domain_reseller_error(self, error: DomainResellerError) -> Dict[str, Any]:
        """Handle known domain reseller errors."""
        # Log the error
        self._log_error(error)
        
        # Track error frequency
        self._track_error_frequency(error)
        
        # Generate response
        response = {
            'error': True,
            'error_code': error.error_code,
            'message': error.message,
            'severity': error.severity.value,
            'category': error.category.value,
            'timestamp': error.timestamp.isoformat(),
            'request_id': error.context.request_id if error.context else None
        }
        
        # Add details for non-production environments
        if self.config.get('debug', False):
            response['details'] = error.details
            response['context'] = self._serialize_context(error.context)
        
        return response
    
    def _handle_unexpected_error(self, error: Exception, context: ErrorContext = None) -> Dict[str, Any]:
        """Handle unexpected errors."""
        # Create a DomainResellerError wrapper
        wrapped_error = DomainResellerError(
            message="An unexpected error occurred",
            error_code="UNEXPECTED_ERROR",
            severity=ErrorSeverity.HIGH,
            category=ErrorCategory.SYSTEM,
            context=context,
            details={'original_error': str(error), 'traceback': traceback.format_exc()}
        )
        
        return self._handle_domain_reseller_error(wrapped_error)
    
    def _log_error(self, error: DomainResellerError):
        """Log error with appropriate level."""
        log_message = f"[{error.category.value.upper()}] {error.message}"
        
        if error.context:
            log_message += f" | User: {error.context.user_id} | Session: {error.context.session_id}"
        
        if error.severity == ErrorSeverity.CRITICAL:
            self.logger.critical(log_message, extra={'error_details': error.details})
        elif error.severity == ErrorSeverity.HIGH:
            self.logger.error(log_message, extra={'error_details': error.details})
        elif error.severity == ErrorSeverity.MEDIUM:
            self.logger.warning(log_message)
        else:
            self.logger.info(log_message)
    
    def _track_error_frequency(self, error: DomainResellerError):
        """Track error frequency for monitoring."""
        key = f"{error.category.value}:{error.error_code}"
        self.error_counts[key] = self.error_counts.get(key, 0) + 1
        
        # Alert on high frequency errors
        if self.error_counts[key] > self.config.get('error_threshold', 10):
            self.logger.critical(f"High frequency error detected: {key} ({self.error_counts[key]} occurrences)")
    
    def _serialize_context(self, context: ErrorContext) -> Dict[str, Any]:
        """Serialize error context for logging."""
        if not context:
            return {}
        
        return {
            'user_id': context.user_id,
            'session_id': context.session_id,
            'request_id': context.request_id,
            'endpoint': context.endpoint,
            'user_agent': context.user_agent,
            'ip_address': context.ip_address,
            'timestamp': context.timestamp.isoformat() if context.timestamp else None
        }

class InputValidator:
    """Comprehensive input validation system."""
    
    @staticmethod
    def validate_domain(domain: str) -> bool:
        """Validate domain name format."""
        if not domain or not isinstance(domain, str):
            raise ValidationError("Domain must be a non-empty string", field="domain", value=domain)
        
        # Basic domain validation
        domain = domain.lower().strip()
        
        # Check length
        if len(domain) > 253:
            raise ValidationError("Domain name too long (max 253 characters)", field="domain", value=domain)
        
        # Check format using regex
        domain_pattern = re.compile(
            r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$'
        )
        
        if not domain_pattern.match(domain):
            raise ValidationError("Invalid domain name format", field="domain", value=domain)
        
        return True
    
    @staticmethod
    def validate_price(price: Union[int, float], field_name: str = "price") -> bool:
        """Validate price values."""
        if price is None:
            raise ValidationError(f"{field_name} is required", field=field_name, value=price)
        
        try:
            price = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"{field_name} must be a valid number", field=field_name, value=price)
        
        if price < 0:
            raise ValidationError(f"{field_name} cannot be negative", field=field_name, value=price)
        
        if price > 1000000:  # $1M limit
            raise ValidationError(f"{field_name} exceeds maximum allowed value", field=field_name, value=price)
        
        return True
    
    @staticmethod
    def validate_roi_percentage(roi: Union[int, float]) -> bool:
        """Validate ROI percentage."""
        if roi is None:
            return True  # ROI can be None for new investments
        
        try:
            roi = float(roi)
        except (ValueError, TypeError):
            raise ValidationError("ROI must be a valid number", field="roi_percentage", value=roi)
        
        if roi < -100:
            raise ValidationError("ROI cannot be less than -100%", field="roi_percentage", value=roi)
        
        if roi > 10000:  # 10,000% limit
            raise ValidationError("ROI exceeds reasonable maximum", field="roi_percentage", value=roi)
        
        return True
    
    @staticmethod
    def validate_risk_score(risk_score: Union[int, float]) -> bool:
        """Validate risk score (0.0 to 1.0)."""
        if risk_score is None:
            return True  # Risk score can be None
        
        try:
            risk_score = float(risk_score)
        except (ValueError, TypeError):
            raise ValidationError("Risk score must be a valid number", field="risk_score", value=risk_score)
        
        if not 0.0 <= risk_score <= 1.0:
            raise ValidationError("Risk score must be between 0.0 and 1.0", field="risk_score", value=risk_score)
        
        return True
    
    @staticmethod
    def validate_niche(niche: str) -> bool:
        """Validate niche field."""
        if not niche or not isinstance(niche, str):
            raise ValidationError("Niche must be a non-empty string", field="niche", value=niche)
        
        niche = niche.strip()
        
        if len(niche) < 2:
            raise ValidationError("Niche must be at least 2 characters", field="niche", value=niche)
        
        if len(niche) > 100:
            raise ValidationError("Niche must be less than 100 characters", field="niche", value=niche)
        
        # Check for valid characters (letters, numbers, spaces, hyphens)
        if not re.match(r'^[a-zA-Z0-9\s\-]+$', niche):
            raise ValidationError("Niche contains invalid characters", field="niche", value=niche)
        
        return True
    
    @staticmethod
    def validate_business_model(business_model: str) -> bool:
        """Validate business model."""
        valid_models = ['affiliate', 'leadgen', 'saas', 'ads', 'ecommerce', 'subscription']
        
        if not business_model:
            raise ValidationError("Business model is required", field="business_model", value=business_model)
        
        if business_model.lower() not in valid_models:
            raise ValidationError(
                f"Invalid business model. Must be one of: {', '.join(valid_models)}",
                field="business_model",
                value=business_model
            )
        
        return True
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email address."""
        if not email or not isinstance(email, str):
            raise ValidationError("Email must be a non-empty string", field="email", value=email)
        
        if not validators.email(email):
            raise ValidationError("Invalid email format", field="email", value=email)
        
        return True

def error_handler_decorator(error_handler: ErrorHandler):
    """Decorator for automatic error handling."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                # Create error context from Flask request if available
                context = ErrorContext()
                if request:
                    context.endpoint = request.endpoint
                    context.user_agent = request.headers.get('User-Agent')
                    context.ip_address = request.remote_addr
                    context.request_id = request.headers.get('X-Request-ID')
                
                error_response = error_handler.handle_error(e, context)
                
                # Return appropriate response based on context
                if request and request.is_json:
                    return jsonify(error_response), 500
                else:
                    raise e  # Re-raise for non-API contexts
        
        return wrapper
    return decorator

def validate_domain_investment_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate domain investment data comprehensively."""
    validator = InputValidator()
    errors = []
    
    # Required fields
    required_fields = ['domain', 'purchase_price', 'purchase_date']
    for field in required_fields:
        if field not in data or data[field] is None:
            errors.append(f"{field} is required")
    
    # Validate individual fields
    try:
        if 'domain' in data:
            validator.validate_domain(data['domain'])
    except ValidationError as e:
        errors.append(e.message)
    
    try:
        if 'purchase_price' in data:
            validator.validate_price(data['purchase_price'], 'purchase_price')
    except ValidationError as e:
        errors.append(e.message)
    
    try:
        if 'sale_price' in data and data['sale_price'] is not None:
            validator.validate_price(data['sale_price'], 'sale_price')
    except ValidationError as e:
        errors.append(e.message)
    
    try:
        if 'roi_percentage' in data:
            validator.validate_roi_percentage(data['roi_percentage'])
    except ValidationError as e:
        errors.append(e.message)
    
    try:
        if 'risk_score' in data:
            validator.validate_risk_score(data['risk_score'])
    except ValidationError as e:
        errors.append(e.message)
    
    try:
        if 'niche' in data:
            validator.validate_niche(data['niche'])
    except ValidationError as e:
        errors.append(e.message)
    
    try:
        if 'business_model' in data:
            validator.validate_business_model(data['business_model'])
    except ValidationError as e:
        errors.append(e.message)
    
    # Business logic validations
    if 'purchase_price' in data and 'sale_price' in data:
        if data['sale_price'] and data['purchase_price']:
            if data['sale_price'] < 0 or data['purchase_price'] < 0:
                errors.append("Prices cannot be negative")
    
    if 'purchase_date' in data and 'sale_date' in data:
        if data['sale_date'] and data['purchase_date']:
            try:
                purchase_date = datetime.fromisoformat(data['purchase_date'].replace('Z', '+00:00'))
                sale_date = datetime.fromisoformat(data['sale_date'].replace('Z', '+00:00'))
                if sale_date < purchase_date:
                    errors.append("Sale date cannot be before purchase date")
            except ValueError:
                errors.append("Invalid date format")
    
    if errors:
        raise ValidationError(f"Validation failed: {'; '.join(errors)}")
    
    return data
