from flask import Flask
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_bcrypt import Bcrypt
from flask_mail import Mail
from .models import db  # ✅ import the one true db here
from .core.licensing import ensure_license
import os
import logging
import time
from flask import request, g

def create_app():
    app = Flask(__name__)
    
    # Load configuration based on environment
    env = os.getenv('FLASK_ENV', 'development')
    if env == 'production':
        app.config.from_object("config.ProductionConfig")
    elif env == 'testing':
        app.config.from_object("config.TestingConfig")
    else:
        app.config.from_object("config.DevelopmentConfig")

    # Optional monitoring: Sentry
    try:
        dsn = os.getenv("SENTRY_DSN")
        if dsn:
            import sentry_sdk
            from sentry_sdk.integrations.flask import FlaskIntegration
            sentry_sdk.init(
                dsn=dsn,
                integrations=[FlaskIntegration()],
                traces_sample_rate=float(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.0")),
                profiles_sample_rate=float(os.getenv("SENTRY_PROFILES_SAMPLE_RATE", "0.0")),
                environment=os.getenv("SENTRY_ENV", os.getenv("FLASK_ENV", "production")),
            )
    except Exception as e:
        logging.getLogger(__name__).warning("Sentry init failed: %s", e)

    # Optional Prometheus request metrics (low-cardinality labels)
    try:
        from prometheus_client import Counter, Histogram

        REQUEST_COUNT = Counter(
            "http_requests_total",
            "Total HTTP requests",
            ["method", "endpoint", "status"],
            multiprocess_mode="livesum",
        )
        REQUEST_LATENCY = Histogram(
            "http_request_duration_seconds",
            "HTTP request latency (seconds)",
            ["method", "endpoint"],
            buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
        )

        @app.before_request
        def _obs_before_request():  # type: ignore[misc]
            g._t0 = time.perf_counter()

        @app.after_request
        def _obs_after_request(resp):  # type: ignore[misc]
            t0 = getattr(g, "_t0", None)
            endpoint = request.endpoint or "unknown"
            method = request.method
            if t0 is not None:
                dt = max(0.0, time.perf_counter() - t0)
                try:
                    REQUEST_LATENCY.labels(method=method, endpoint=endpoint).observe(dt)
                except Exception:
                    pass
            try:
                REQUEST_COUNT.labels(method=method, endpoint=endpoint, status=str(resp.status_code)).inc()
            except Exception:
                pass
            return resp
    except Exception as e:
        logging.getLogger(__name__).warning("Prometheus metrics init failed: %s", e)

    # Initialize extensions
    db.init_app(app)
    migrate = Migrate(app, db)
    
    # Initialize authentication
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        from .models import User
        return User.query.get(int(user_id))
    
    # Initialize security extensions
    csrf = CSRFProtect()
    if app.config.get('WTF_CSRF_ENABLED', True):
        csrf.init_app(app)
    
    bcrypt = Bcrypt(app)
    mail = Mail(app)
    
    # Initialize rate limiting
    limiter = Limiter(
        key_func=get_remote_address,
        app=app,
        default_limits=["200 per day", "50 per hour"] if app.config.get('RATELIMIT_ENABLED') else [],
        storage_uri=app.config.get('RATELIMIT_STORAGE_URI')
    )

    # Optional: enforce license if enabled via env
    ensure_license(app)

    # now import and register blueprints (AFTER db.init_app)
    from .auth import auth_bp
    from .ui import dashboard_bp
    from .ui.valuation import valuation_bp
    from .ui.prediction import prediction_bp
    from .ui.agents import agents_bp
    from .ui.health import health_bp
    try:
        from .ui.metrics import metrics_bp
    except Exception:
        metrics_bp = None

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(valuation_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(agents_bp)
    app.register_blueprint(health_bp)
    if metrics_bp is not None:
        app.register_blueprint(metrics_bp)

    return app

# expose db so `from app import db` still works
__all__ = ["create_app", "db"]

# Package version (read by setup.py)
__version__ = "0.1.0"
