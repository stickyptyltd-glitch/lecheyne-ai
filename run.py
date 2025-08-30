#!/usr/bin/env python3
"""
Lecheyne AI - Domain Investment Platform
Advanced AI-powered domain intelligence platform
"""

from app import create_app, db
from app.ui.premium_dashboard import premium_bp
import os
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

app = create_app()

# Register premium blueprint
app.register_blueprint(premium_bp)

@app.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    return {'status': 'healthy', 'platform': 'Lecheyne AI', 'version': '1.0.0'}

@app.route('/readyz')
def readiness_check():
    """Readiness check for Kubernetes/Docker"""
    try:
        # Test database connection
        db.session.execute('SELECT 1')
        return {'status': 'ready', 'database': 'connected'}
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return {'status': 'not ready', 'error': str(e)}, 503

def main():
    """Main application entry point"""
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV', 'development') == 'development'
    
    logger.info(f"Starting Lecheyne AI on port {port}")
    logger.info(f"Debug mode: {debug}")
    logger.info("🧠 AI-Powered Domain Investment Platform")
    logger.info("🏆 89% Accuracy • 30x Faster • Melbourne Built")
    
    app.run(host='0.0.0.0', port=port, debug=debug)

if __name__ == "__main__":
    main()