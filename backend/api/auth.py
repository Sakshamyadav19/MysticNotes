"""Authentication endpoints."""
from flask import Blueprint, jsonify, request
import secrets
from datetime import datetime, timedelta

bp = Blueprint("auth", __name__)

# In-memory token storage (for demo - use Redis in production)
tokens = {}


@bp.route("/start", methods=["POST"])
def start_session():
    """
    Start a new session and return a session token.
    
    POST /api/auth/start
    Response: { "token": "<sessionToken>" }
    """
    # Generate a secure random token
    token = secrets.token_urlsafe(32)
    
    # Store token with expiration (24 hours)
    tokens[token] = {
        "created_at": datetime.utcnow(),
        "expires_at": datetime.utcnow() + timedelta(hours=24)
    }
    
    return jsonify({"token": token}), 200


def validate_token(token: str) -> bool:
    """
    Validate a session token.
    
    Args:
        token: Session token to validate
        
    Returns:
        True if token is valid, False otherwise
    """
    if not token:
        return False
    
    if token not in tokens:
        return False
    
    # Check expiration
    token_data = tokens[token]
    if datetime.utcnow() > token_data["expires_at"]:
        del tokens[token]
        return False
    
    return True


def get_token_from_request() -> str:
    """
    Extract token from Authorization header.
    
    Returns:
        Token string or None
    """
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        return auth_header[7:]
    return None

