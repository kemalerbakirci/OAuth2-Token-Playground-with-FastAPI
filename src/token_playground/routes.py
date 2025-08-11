"""OAuth2 Token Playground - Protected API routes with scope-based authorization."""

from typing import Dict

from fastapi import APIRouter, Depends, HTTPException, Security, status
from fastapi.security import OAuth2PasswordBearer

from .scopes import validate_scope_in_token
from .tokens import decode_token, get_token_scopes, get_token_subject

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="token",
    scopes={
        "read:data": "Read access to data endpoints",
        "write:ingest": "Write access to data ingestion endpoints", 
        "delete:logs": "Permission to delete log files and records"
    }
)

router = APIRouter()

async def get_current_user_with_scopes(
    required_scopes: list = [],
    token: str = Security(oauth2_scheme)
) -> Dict:
    """
    Dependency to get current user and validate required scopes.
    
    Args:
        required_scopes: List of scopes required for the endpoint
        token: JWT token from Authorization header
        
    Returns:
        Dict: User information with validated scopes
        
    Raises:
        HTTPException: If token is invalid or scopes are insufficient
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Decode token to validate it
        payload = decode_token(token)
        username = get_token_subject(token)
        if username is None:
            raise credentials_exception
            
        # Get token scopes
        token_scopes = get_token_scopes(token)
        
        # Validate required scopes
        for required_scope in required_scopes:
            if not validate_scope_in_token(token_scopes, required_scope):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Not enough permissions. Required scope: {required_scope}",
                )
        
        return {
            "username": username,
            "scopes": token_scopes,
            "token_payload": payload
        }
        
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise credentials_exception

# Convenience functions for specific scope requirements
async def require_read_scope(token: str = Security(oauth2_scheme)) -> Dict:
    """Require read:data scope."""
    return await get_current_user_with_scopes(["read:data"], token)

async def require_write_scope(token: str = Security(oauth2_scheme)) -> Dict:
    """Require write:ingest scope."""
    return await get_current_user_with_scopes(["write:ingest"], token)

async def require_delete_scope(token: str = Security(oauth2_scheme)) -> Dict:
    """Require delete:logs scope."""
    return await get_current_user_with_scopes(["delete:logs"], token)

@router.get("/read")
async def read_data(current_user: Dict = Depends(require_read_scope)) -> Dict:
    """
    Read data endpoint - requires 'read:data' scope.
    
    Returns:
        Dict: Sample data response
    """
    return {
        "message": "Successfully accessed read endpoint",
        "data": {
            "sensor_readings": [
                {"id": 1, "temperature": 23.5, "humidity": 65.2, "timestamp": "2025-08-11T10:00:00Z"},
                {"id": 2, "temperature": 24.1, "humidity": 63.8, "timestamp": "2025-08-11T10:15:00Z"},
                {"id": 3, "temperature": 22.9, "humidity": 66.1, "timestamp": "2025-08-11T10:30:00Z"}
            ]
        },
        "user": current_user["username"],
        "scopes": current_user["scopes"]
    }

@router.post("/ingest")
async def ingest_data(current_user: Dict = Depends(require_write_scope)) -> Dict:
    """
    Data ingestion endpoint - requires 'write:ingest' scope.
    
    Returns:
        Dict: Ingestion confirmation response
    """
    return {
        "message": "Successfully accessed ingest endpoint",
        "status": "Data ingestion simulated",
        "ingested_records": 150,
        "processing_time_ms": 245,
        "user": current_user["username"],
        "scopes": current_user["scopes"]
    }

@router.delete("/delete")
async def delete_logs(current_user: Dict = Depends(require_delete_scope)) -> Dict:
    """
    Log deletion endpoint - requires 'delete:logs' scope.
    
    Returns:
        Dict: Deletion confirmation response
    """
    return {
        "message": "Successfully accessed delete endpoint", 
        "status": "Log deletion simulated",
        "deleted_files": [
            "app.log.2025-08-10",
            "error.log.2025-08-09", 
            "access.log.2025-08-08"
        ],
        "freed_space_mb": 125.7,
        "user": current_user["username"],
        "scopes": current_user["scopes"]
    }

@router.get("/protected-info")
async def get_protected_info(
    token: str = Security(oauth2_scheme)
) -> Dict:
    """
    General protected endpoint - requires valid token but no specific scopes.
    
    Returns:
        Dict: General protected information
    """
    current_user = await get_current_user_with_scopes([], token)
    
    return {
        "message": "This is a protected endpoint accessible with any valid token",
        "user_info": {
            "username": current_user["username"],
            "available_scopes": current_user["scopes"],
            "token_issued_at": current_user["token_payload"].get("iat"),
            "token_expires_at": current_user["token_payload"].get("exp")
        }
    }
