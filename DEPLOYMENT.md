# Enterprise Deployment Guide

## 🚀 Quick Deploy (Secure Configuration)

### Phase 1: Immediate Security Setup (CRITICAL)

```bash
# 1. Generate secure secrets
python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))" >> .env.production
python3 -c "import secrets; print('WTF_CSRF_SECRET_KEY=' + secrets.token_hex(32))" >> .env.production

# 2. Copy production template
cp .env.template .env.production

# 3. Edit .env.production with your actual values:
#    - Change all passwords
#    - Set PostgreSQL connection
#    - Configure email settings
#    - Set your domain name
```

### Phase 2: Database Setup

```bash
# Install PostgreSQL
sudo apt update && sudo apt install postgresql postgresql-contrib

# Create database user and database
sudo -u postgres psql
CREATE DATABASE domain_reseller;
CREATE USER domain_user WITH ENCRYPTED PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE domain_reseller TO domain_user;
\q

# Update .env.production
SQLALCHEMY_DATABASE_URI=postgresql://domain_user:your_secure_password@localhost:5432/domain_reseller
```

### Phase 3: Redis Setup (Rate Limiting)

```bash
# Install Redis
sudo apt install redis-server

# Configure Redis persistence
sudo systemctl enable redis-server
sudo systemctl start redis-server

# Update .env.production
REDIS_URL=redis://localhost:6379/0
```

### Phase 4: Application Setup

```bash
# Install dependencies
.venv/bin/pip install -r requirements.txt

# Initialize database with production config
FLASK_ENV=production .venv/bin/python create_db.py

# Test production startup
FLASK_ENV=production .venv/bin/python run.py
```

## 🔒 Production Security Checklist

### Critical Security Tasks (Complete Before Going Live)

- [ ] **Secrets Management**
  - [ ] Change `SECRET_KEY` from default
  - [ ] Change `ADMIN_PASSWORD` from default
  - [ ] Generate secure `WTF_CSRF_SECRET_KEY`
  - [ ] Update all API credentials

- [ ] **SSL/TLS Configuration**
  - [ ] Install SSL certificate
  - [ ] Configure NGINX with TLS
  - [ ] Enable `SESSION_COOKIE_SECURE=True`
  - [ ] Set up automatic certificate renewal

- [ ] **Database Security**
  - [ ] Use PostgreSQL (not SQLite)
  - [ ] Create dedicated database user
  - [ ] Enable connection pooling
  - [ ] Configure regular backups

- [ ] **Network Security**
  - [ ] Configure firewall rules
  - [ ] Enable rate limiting with Redis
  - [ ] Set up monitoring alerts
  - [ ] Configure log rotation

## 🐳 Docker Production Deployment

### Build Production Image

```bash
# Build with production config
docker-compose -f docker-compose.yml --profile tls build

# Start with PostgreSQL and Redis
docker-compose -f docker-compose.yml --profile tls up -d
```

### Environment Configuration

```bash
# Create production environment file
cat > .env.production << EOF
FLASK_ENV=production
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
WTF_CSRF_SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")

# Database
SQLALCHEMY_DATABASE_URI=postgresql://domain:SECURE_PASSWORD@db:5432/domain

# Security
SESSION_COOKIE_SECURE=True
WTF_CSRF_ENABLED=True
RATELIMIT_ENABLED=True

# Admin
ADMIN_EMAIL=admin@yourdomain.com
ADMIN_PASSWORD=SECURE_ADMIN_PASSWORD

# External APIs
GODADDY_API_KEY=your_actual_key
GODADDY_API_SECRET=your_actual_secret
FLIPPA_EMAIL=your_email
FLIPPA_PASSWORD=your_password

# Monitoring
SENTRY_DSN=https://your-sentry-dsn@sentry.io/project
EOF
```

## 🔧 NGINX Configuration

### Reverse Proxy Setup

```nginx
# /etc/nginx/sites-available/domain-reseller
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;
    
    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    # Security Headers
    add_header X-Content-Type-Options nosniff;
    add_header X-Frame-Options DENY;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    
    # Rate Limiting
    limit_req_zone $binary_remote_addr zone=login:10m rate=5r/m;
    limit_req_zone $binary_remote_addr zone=api:10m rate=100r/h;
    
    location /auth/login {
        limit_req zone=login burst=3 nodelay;
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /api/ {
        limit_req zone=api burst=10 nodelay;
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
    
    # Static files
    location /static {
        alias /opt/domain-reseller/static;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

## 📊 Monitoring & Logging

### Application Monitoring

```bash
# Install monitoring tools
pip install sentry-sdk prometheus-client

# Configure Sentry (application errors)
SENTRY_DSN=https://your-project@sentry.io/project-id

# Configure Prometheus metrics
PROMETHEUS_MULTIPROC_DIR=/tmp/prometheus_metrics
```

### Log Configuration

```python
# Add to production config
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    file_handler = RotatingFileHandler(
        'logs/domain_reseller.log', 
        maxBytes=10240000, 
        backupCount=10
    )
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
```

### Health Check Monitoring

```bash
# Test health endpoints
curl -f http://localhost:8000/healthz || exit 1
curl -f http://localhost:8000/readyz || exit 1

# Set up monitoring alerts
# - Failed login attempts
# - High error rates
# - Database connectivity
# - Memory/CPU usage
```

## 🔄 Backup & Recovery

### Database Backup

```bash
#!/bin/bash
# backup_db.sh
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump domain_reseller > "/backup/domain_reseller_$DATE.sql"
gzip "/backup/domain_reseller_$DATE.sql"

# Keep only last 7 days
find /backup -name "domain_reseller_*.sql.gz" -mtime +7 -delete
```

### Application Backup

```bash
#!/bin/bash
# backup_app.sh
tar -czf "/backup/app_$(date +%Y%m%d).tar.gz" \
    /opt/domain-reseller \
    --exclude=".venv" \
    --exclude="__pycache__" \
    --exclude="*.pyc"
```

## 🚨 Security Monitoring

### Failed Login Alerts

```sql
-- Monitor failed logins
SELECT 
    email, 
    failed_login_attempts, 
    locked_until,
    created_at
FROM users 
WHERE failed_login_attempts >= 3 
ORDER BY failed_login_attempts DESC;
```

### Suspicious Activity Detection

```python
# Add to monitoring script
from datetime import datetime, timedelta

# Check for multiple failed logins from same IP
suspicious_ips = db.session.query(
    UserSession.ip_address
).filter(
    UserSession.created_at > datetime.utcnow() - timedelta(hours=1)
).group_by(UserSession.ip_address).having(
    db.func.count(UserSession.ip_address) > 10
).all()
```

## 🎯 Performance Optimization

### Database Optimization

```sql
-- Add indexes for better performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_user_sessions_token ON user_sessions(session_token);
CREATE INDEX idx_sales_history_date ON sales_history(date);
CREATE INDEX idx_domains_name ON domains(name);
```

### Redis Configuration

```bash
# /etc/redis/redis.conf optimizations
maxmemory 256mb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
```

### Application Performance

```python
# Add to production config
SQLALCHEMY_ENGINE_OPTIONS = {
    'pool_size': 20,
    'pool_timeout': 30,
    'pool_recycle': 3600,
    'max_overflow': 30,
    'pool_pre_ping': True,
}
```

## 🔧 Troubleshooting

### Common Issues

**Authentication Not Working:**
```bash
# Check SECRET_KEY is set
echo $SECRET_KEY

# Verify database connection
.venv/bin/python -c "from app import create_app, db; app=create_app(); app.app_context().push(); print(db.engine.url)"

# Check admin user exists
.venv/bin/python -c "from app import create_app, db; from app.models import User; app=create_app(); app.app_context().push(); print(User.query.filter_by(role='admin').first())"
```

**Rate Limiting Issues:**
```bash
# Check Redis connection
redis-cli ping

# Clear rate limiting data
redis-cli FLUSHDB
```

**Database Issues:**
```bash
# Check PostgreSQL connection
psql -h localhost -U domain_user -d domain_reseller -c "SELECT version();"

# Recreate tables if needed
.venv/bin/python create_db.py
```

## 📈 Scaling Considerations

### Horizontal Scaling

- Use PostgreSQL with connection pooling
- Implement Redis Cluster for rate limiting
- Add load balancer (NGINX/HAProxy)
- Use CDN for static assets
- Implement database read replicas

### Vertical Scaling

- Monitor memory usage (SQLAlchemy pool)
- Optimize database queries
- Add application-level caching
- Use async workers (Celery) for background tasks

---

**🔥 CRITICAL**: This application contains enterprise security features but requires proper configuration. Always test in staging before production deployment.