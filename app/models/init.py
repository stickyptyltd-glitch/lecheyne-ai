# app/models/__init__.py
from flask_sqlalchemy import SQLAlchemy

# One true DB handle
db = SQLAlchemy()

# Optional: import model classes so Alembic can autogenerate migrations
# (Leave these as soft imports so missing files don't break import.)
try:
    from .domain import Domain  # noqa: F401
except Exception:
    pass

try:
    from .valuation import Valuation  # noqa: F401
except Exception:
    pass

try:
    from .sales_history import SalesHistory  # noqa: F401
except Exception:
    pass
