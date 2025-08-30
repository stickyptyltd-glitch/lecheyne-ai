# Security Implementation Guide

## 🔐 Authentication System

The Lecheyne AI platform now includes enterprise-grade authentication and security features.

### Quick Start

1. **Setup Database & Admin User**:
   ```bash
   # Install dependencies
   .venv/bin/pip install Flask-Login Flask-WTF Flask-Limiter Flask-Mail Flask-Bcrypt WTForms
   
   # Create database and admin user
   .venv/bin/python create_db.py
   ```

2. **Start Application**:
   ```bash
   .venv/bin/python run.py
   ```

3. **Login**:
   - URL: `http://localhost:5000/auth/login`
   - Email: `admin@localhost`
   - Password: `admin123`
   - **⚠️ Change default password immediately!**

## 🛡️ Security Features Implemented

### Authentication & Authorization

✅ **Flask-Login Integration**
- Session-based authentication
- User login/logout functionality  
- Role-based access control (admin, manager, user)
- Account lockout after 5 failed attempts

✅ **Password Security**
- Bcrypt password hashing (12 rounds)
- Strong password requirements (8+ chars, mixed case, numbers, symbols)
- Password change functionality

✅ **Session Management**
- Secure session configuration
- Session tracking with IP and User-Agent
- Configurable session timeout (default: 1 hour)

### Input Validation & CSRF Protection

✅ **WTForms Integration**
- Server-side form validation
- CSRF token protection
- Input sanitization

✅ **Rate Limiting**
- Login attempts: 5 per minute
- Registration: 3 per minute  
- Password reset: 3 per minute
- API endpoints: 100/hour default

### Security Headers

✅ **HTTP Security Headers**
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security` (HTTPS only)

### Database Security

✅ **SQLAlchemy ORM**
- SQL injection prevention
- Connection pooling
- Proper transactions

## 🔧 Configuration

### Environment Variables

**Critical Security Settings:**
```bash
# Required - Generate with: python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY=your-64-char-secure-key-here

# Authentication
ADMIN_EMAIL=admin@yourdomain.com
ADMIN_PASSWORD=your-secure-admin-password

# Session Security (Production)
SESSION_COOKIE_SECURE=True
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=Lax

# CSRF Protection
WTF_CSRF_ENABLED=True
WTF_CSRF_SECRET_KEY=another-64-char-secure-key

# Rate Limiting
RATELIMIT_ENABLED=True
RATELIMIT_DEFAULT=100/hour
RATELIMIT_STORAGE_URI=redis://localhost:6379
```

### Production Configuration

**Database:**
```bash
# Use PostgreSQL in production
SQLALCHEMY_DATABASE_URI=postgresql://username:password@localhost:5432/domain_reseller

# Connection pooling
SQLALCHEMY_POOL_SIZE=20
SQLALCHEMY_POOL_TIMEOUT=30
SQLALCHEMY_MAX_OVERFLOW=30
```

**Security:**
```bash
FLASK_ENV=production
BCRYPT_LOG_ROUNDS=12
MAX_CONTENT_LENGTH=16777216  # 16MB
```

## 🚨 Security Checklist

### Before Production Deployment

- [ ] Change all default passwords
- [ ] Generate secure SECRET_KEY (64+ characters)
- [ ] Enable HTTPS with valid SSL certificate
- [ ] Configure PostgreSQL database
- [ ] Set up Redis for rate limiting
- [ ] Enable CSRF protection
- [ ] Configure secure session cookies
- [ ] Set up monitoring and alerting
- [ ] Review and update API credentials
- [ ] Test authentication flows
- [ ] Enable security headers
- [ ] Configure backup strategy

### Ongoing Security

- [ ] Regular security updates
- [ ] Monitor failed login attempts
- [ ] Review user access permissions
- [ ] Rotate API keys and secrets
- [ ] Monitor application logs
- [ ] Perform security audits
- [ ] Update dependency packages
- [ ] Test disaster recovery

## 🔍 API Security

All API endpoints now require authentication:

```python
from flask_login import login_required

@app.route('/api/sensitive-data')
@login_required
def get_sensitive_data():
    # Only authenticated users can access
    pass
```

### Protected Routes

- `/` - Dashboard (requires login)
- `/sales/*` - Sales management
- `/valuation/*` - Domain valuation
- `/agents/*` - AI agents
- `/import/*` - Data import
- `/builder` - Site builder
- `/settings` - Configuration

### Public Routes

- `/auth/login` - Login page
- `/auth/register` - Registration (if enabled)
- `/healthz` - Health check
- `/readyz` - Readiness check

## 🔐 User Management

### User Roles

**Admin:**
- Full system access
- User management
- Configuration changes
- View all data

**Manager:**
- Limited admin functions
- Team management
- Reports access

**User:**
- Basic functionality
- Own data only
- Limited features

### Account Security

**Password Requirements:**
- Minimum 8 characters
- At least 1 uppercase letter
- At least 1 lowercase letter  
- At least 1 number
- At least 1 special character

**Account Lockout:**
- 5 failed attempts = 30 minute lockout
- Automatic unlock after timeout
- Admin can manually unlock accounts

## 🛠️ Development Security

### Development Environment

```bash
# Copy development config
cp .env.development .env

# Development settings automatically:
# - Disable CSRF protection
# - Use HTTP cookies
# - Disable rate limiting
# - Enable debug mode
```

### Security Testing

```bash
# Test authentication
.venv/bin/python -m pytest tests/test_auth.py

# Test security headers
curl -I http://localhost:5000/auth/login

# Test rate limiting
# (Make multiple requests quickly)
```

## 🚨 Security Incidents

### Failed Login Monitoring

Check user sessions table:
```sql
SELECT * FROM user_sessions WHERE is_active = false;
SELECT email, failed_login_attempts, locked_until 
FROM users WHERE failed_login_attempts > 0;
```

### Suspicious Activity

1. **Multiple Failed Logins**: Account lockout activated
2. **Unusual Session Patterns**: Review `user_sessions` table
3. **API Abuse**: Rate limiting in effect
4. **Data Access Anomalies**: Check application logs

## 📚 Additional Resources

- [Flask-Login Documentation](https://flask-login.readthedocs.io/)
- [Flask-WTF Security](https://flask-wtf.readthedocs.io/en/stable/csrf.html)
- [OWASP Security Guidelines](https://owasp.org/www-project-top-ten/)
- [SQLAlchemy Security](https://docs.sqlalchemy.org/en/14/core/security.html)

---

**⚠️ Important**: This security implementation provides enterprise-grade protection but requires proper configuration and maintenance. Always follow security best practices and keep dependencies updated.