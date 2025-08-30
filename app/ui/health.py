from flask import Blueprint, jsonify, current_app
from datetime import datetime
import importlib
from sqlalchemy import text

health_bp = Blueprint("health", __name__)


@health_bp.get("/healthz")
def healthz():
    version = getattr(importlib.import_module("app"), "__version__", "unknown")
    return jsonify({
        "status": "ok",
        "time": datetime.utcnow().isoformat() + "Z",
        "service": "domain-reseller",
        "version": version,
    }), 200


@health_bp.get("/readyz")
def readyz():
    try:
        # Verify DB connectivity if configured
        from app import db  # lazy import to avoid cycles

        db.session.execute(text("SELECT 1"))
        return jsonify({
            "status": "ready",
            "db": "ok",
            "time": datetime.utcnow().isoformat() + "Z",
        }), 200
    except Exception as e:
        return jsonify({
            "status": "degraded",
            "db": "error",
            "error": str(e),
            "time": datetime.utcnow().isoformat() + "Z",
        }), 503
