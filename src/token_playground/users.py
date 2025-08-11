"""OAuth2 Token Playground - Mock user database and credential validation."""

from typing import Dict, List, Optional
from .scopes import AVAILABLE_SCOPES

# Mock user database with username, password, and allowed scopes
USERS_DB = {
    "admin": {
        "password": "secret",
        "scopes": list(AVAILABLE_SCOPES.keys()),  # Admin has all scopes
        "full_name": "System Administrator"
    },
    "viewer": {
        "password": "password", 
        "scopes": ["read:data"],  # Viewer can only read data
        "full_name": "Data Viewer"
    },
    "writer": {
        "password": "password",
        "scopes": ["read:data", "write:ingest"],  # Writer can read and ingest
        "full_name": "Data Writer"
    },
    "operator": {
        "password": "password",
        "scopes": ["write:ingest", "delete:logs"],  # Operator can ingest and delete
        "full_name": "System Operator"
    }
}

def get_user(username: str) -> Optional[Dict]:
    """
    Retrieve user information by username.
    
    Args:
        username: The username to look up
        
    Returns:
        Dict containing user info or None if user not found
    """
    return USERS_DB.get(username)

def authenticate_user(username: str, password: str) -> Optional[Dict]:
    """
    Authenticate user with username and password.
    
    Args:
        username: The username
        password: The password
        
    Returns:
        Dict containing user info if authentication successful, None otherwise
    """
    user = get_user(username)
    if user and user["password"] == password:
        return user
    return None

def get_user_scopes(username: str) -> List[str]:
    """
    Get the allowed scopes for a user.
    
    Args:
        username: The username
        
    Returns:
        List of scopes the user is allowed to request
    """
    user = get_user(username)
    return user["scopes"] if user else []

def validate_user_scopes(username: str, requested_scopes: List[str]) -> List[str]:
    """
    Validate that the user is allowed to request the given scopes.
    
    Args:
        username: The username
        requested_scopes: List of scopes being requested
        
    Returns:
        List of valid scopes (intersection of requested and allowed)
    """
    user_scopes = get_user_scopes(username)
    return [scope for scope in requested_scopes if scope in user_scopes]

def get_all_users() -> Dict[str, Dict]:
    """
    Get all users (for demonstration purposes).
    
    Returns:
        Dictionary of all users with their information
    """
    # Return copy without passwords for security
    safe_users = {}
    for username, user_data in USERS_DB.items():
        safe_users[username] = {
            "full_name": user_data["full_name"],
            "scopes": user_data["scopes"]
        }
    return safe_users
