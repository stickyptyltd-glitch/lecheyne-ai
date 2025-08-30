#!/usr/bin/env python3
"""Simple database creation script"""
import os
import sys

# Set environment for development
os.environ['FLASK_ENV'] = 'development' 
os.environ['SECRET_KEY'] = 'dev-secret-key-change-for-production'
os.environ['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'

sys.path.insert(0, os.path.dirname(__file__))

try:
    from app import create_app, db
    from app.models import User, UserSession, Domain, SalesHistory, Valuation
    
    app = create_app()
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        
        # Create admin user
        admin_email = os.getenv('ADMIN_EMAIL', 'admin@localhost')
        admin_password = os.getenv('ADMIN_PASSWORD', 'admin123')
        
        existing_admin = User.query.filter_by(email=admin_email).first()
        if not existing_admin:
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
        else:
            print(f"✓ Admin user {admin_email} already exists")
        
        print("✅ Database setup complete!")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)