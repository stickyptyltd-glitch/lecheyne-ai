#!/usr/bin/env python3
"""
Authentication system initialization script.
This script sets up the database and creates the initial admin user.
"""

import os
import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

def install_dependencies():
    """Install required packages if not already installed"""
    import subprocess
    
    required_packages = [
        "Flask-Login==0.6.3",
        "Flask-WTF==1.2.1", 
        "Flask-Limiter==3.5.0",
        "Flask-Mail==0.9.1",
        "Flask-Bcrypt==1.0.1",
        "WTForms==3.1.2"
    ]
    
    for package in required_packages:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✓ Installed {package}")
        except subprocess.CalledProcessError:
            print(f"✗ Failed to install {package}")

def create_database_tables():
    """Create database tables"""
    try:
        # Ensure SECRET_KEY is set for development
        if not os.getenv('SECRET_KEY'):
            os.environ['SECRET_KEY'] = 'dev-secret-key-for-setup-only'
        
        from app import create_app, db
        from app.models import User, UserSession, Domain, SalesHistory, Valuation
        
        app = create_app()
        with app.app_context():
            # Create all tables
            db.create_all()
            print("✓ Database tables created successfully")
            return app
    except Exception as e:
        print(f"✗ Error creating database tables: {e}")
        return None

def create_admin_user(app):
    """Create initial admin user"""
    try:
        from app.models import User, db
        
        with app.app_context():
            # Check if admin already exists
            admin_email = os.getenv('ADMIN_EMAIL', 'admin@localhost')
            admin_password = os.getenv('ADMIN_PASSWORD', 'admin123')
            
            existing_admin = User.query.filter_by(email=admin_email).first()
            if existing_admin:
                print(f"✓ Admin user {admin_email} already exists")
                return existing_admin
            
            # Create admin user
            admin_user = User(
                email=admin_email,
                first_name="System",
                last_name="Administrator",
                role="admin",
                is_active=True,
                is_verified=True
            )
            admin_user.set_password(admin_password)
            
            db.session.add(admin_user)
            db.session.commit()
            
            print(f"✓ Created admin user: {admin_email}")
            print(f"  Password: {admin_password}")
            print("  IMPORTANT: Change the default password immediately!")
            return admin_user
            
    except Exception as e:
        print(f"✗ Error creating admin user: {e}")
        return None

def verify_security_config():
    """Verify security configuration"""
    issues = []
    
    # Check environment variables
    secret_key = os.getenv('SECRET_KEY')
    if not secret_key or secret_key == 'dev-secret-key-change-for-production':
        issues.append("SECRET_KEY should be changed for production")
    
    flask_env = os.getenv('FLASK_ENV')
    if flask_env == 'production':
        if os.getenv('SESSION_COOKIE_SECURE', 'True').lower() != 'true':
            issues.append("SESSION_COOKIE_SECURE should be True in production")
        if os.getenv('WTF_CSRF_ENABLED', 'True').lower() != 'true':
            issues.append("WTF_CSRF_ENABLED should be True in production")
    
    if issues:
        print("\n⚠️  Security Configuration Warnings:")
        for issue in issues:
            print(f"   - {issue}")
    else:
        print("✓ Security configuration looks good")

def main():
    print("🔐 Domain Reseller Authentication Setup")
    print("=" * 50)
    
    # Step 1: Install dependencies
    print("\n📦 Installing authentication dependencies...")
    install_dependencies()
    
    # Step 2: Create database tables
    print("\n🗄️  Setting up database...")
    app = create_database_tables()
    
    if not app:
        print("Failed to create database. Exiting.")
        return False
    
    # Step 3: Create admin user  
    print("\n👤 Creating admin user...")
    admin_user = create_admin_user(app)
    
    if not admin_user:
        print("Failed to create admin user. Exiting.")
        return False
        
    # Step 4: Verify configuration
    print("\n🔒 Verifying security configuration...")
    verify_security_config()
    
    print("\n✅ Authentication setup complete!")
    print("\n🚀 You can now start the application with:")
    print("   python run.py")
    print("\n🔑 Login with:")
    print(f"   Email: {os.getenv('ADMIN_EMAIL', 'admin@localhost')}")
    print(f"   Password: {os.getenv('ADMIN_PASSWORD', 'admin123')}")
    
    return True

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)