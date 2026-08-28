"""
Vercel serverless function entry point for the Flask backend.
Vercel auto-detects Flask and wraps the WSGI app automatically.
"""
import os
import sys

# Ensure the backend directory is on the Python path
_backend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "backend")
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from app import create_app
from app.extensions import db

app = create_app(os.environ.get("FLASK_ENV", "production"))

# Initialize database tables on cold start
with app.app_context():
    db.create_all()
