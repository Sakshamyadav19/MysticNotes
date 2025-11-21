"""Flask application entry point for StudyBuddy backend."""
from flask import Flask
from flask_cors import CORS
from config import config
import os

def create_app(config_name=None):
    """Create and configure Flask application."""
    app = Flask(__name__)
    
    # Load configuration
    config_name = config_name or os.getenv("FLASK_ENV", "development")
    app.config.from_object(config.get(config_name, config["default"]))
    
    # Enable CORS
    CORS(app, origins=app.config["CORS_ORIGINS"])
    
    # Register blueprints
    from api.routes import register_routes
    register_routes(app)
    
    @app.route("/health")
    def health():
        """Health check endpoint."""
        return {"status": "ok", "service": "studybuddy-backend"}
    
    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5001, debug=app.config["DEBUG"])
