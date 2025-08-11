"""OAuth2 Token Playground - Available scopes and validation."""

from typing import List

# Define all available scopes in the application
AVAILABLE_SCOPES = {
    "read:data": "Read access to data endpoints",
    "write:ingest": "Write access to data ingestion endpoints", 
    "delete:logs": "Permission to delete log files and records"
}

def get_available_scopes() -> dict:
    """Return all available scopes with their descriptions."""
    return AVAILABLE_SCOPES

def validate_scope_in_token(token_scopes: List[str], required_scope: str) -> bool:
    """
    Validate if a required scope is present in the token's scope list.
    
    Args:
        token_scopes: List of scopes from the decoded JWT token
        required_scope: The scope required for the current operation
        
    Returns:
        bool: True if the required scope is present, False otherwise
    """
    return required_scope in token_scopes

def validate_scopes_request(requested_scopes: List[str]) -> List[str]:
    """
    Validate that all requested scopes are valid/available.
    
    Args:
        requested_scopes: List of scopes requested by the user
        
    Returns:
        List[str]: List of valid scopes (filters out invalid ones)
    """
    return [scope for scope in requested_scopes if scope in AVAILABLE_SCOPES]

def get_scope_description(scope: str) -> str:
    """
    Get human-readable description for a scope.
    
    Args:
        scope: The scope identifier
        
    Returns:
        str: Description of the scope or "Unknown scope" if not found
    """
    return AVAILABLE_SCOPES.get(scope, "Unknown scope")
