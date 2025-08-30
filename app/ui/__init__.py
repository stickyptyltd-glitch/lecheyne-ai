# app/ui/__init__.py
from flask import Blueprint

ui_bp = Blueprint("ui", __name__, template_folder="templates", static_folder="static")
dashboard_bp = ui_bp  # main UI blueprint

from . import dashboard  # registers routes
