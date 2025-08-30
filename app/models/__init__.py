# app/models/__init__.py
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import all models here to ensure they're registered
from .domain import Domain
from .sales_history import SalesHistory
from .valuation import Valuation
from .user import User, UserSession

__all__ = ["db", "Domain", "SalesHistory", "Valuation", "User", "UserSession"]
