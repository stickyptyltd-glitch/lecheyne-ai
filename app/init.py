# app/__init__.py
from flask import Flask
from flask_migrate import Migrate
from app.models import db

def create_app():
    app = Flask(__name__)
    app.config.from_object("config.Config")  # ensure this exists

    db.init_app(app)
    Migrate(app, db)

    # Import/register blueprints AFTER init to avoid circulars
    from .ui.dashboard import dashboard_bp
    from .ui.valuation import valuation_bp
    from .ui.prediction import prediction_bp
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(valuation_bp)
    app.register_blueprint(prediction_bp)

    return app

__all__ = []
