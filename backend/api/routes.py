"""Route registration for StudyBuddy API."""
from flask import Flask


def register_routes(app: Flask):
    """Register all API routes."""
    from api import auth, packages
    
    # Authentication routes
    app.register_blueprint(auth.bp, url_prefix="/api/auth")
    
    # Package routes
    app.register_blueprint(packages.bp, url_prefix="/api/packages")

