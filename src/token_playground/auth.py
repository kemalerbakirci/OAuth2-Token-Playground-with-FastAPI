"""OAuth2 Token Playground - Authentication endpoints."""

from datetime import timedelta
from typing import List, Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel

from .scopes import validate_scopes_request
from .tokens import create_access_token
from .users import authenticate_user, validate_user_scopes

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="token",
    scopes={
        "read:data": "Read access to data endpoints",
        "write:ingest": "Write access to data ingestion endpoints",
        "delete:logs": "Permission to delete log files and records"
    }
)

class Token(BaseModel):
    """Token response model."""
    access_token: str
    token_type: str
    expires_in: int
    scope: str

class TokenRequest(BaseModel):
    """Extended token request with scopes and TTL."""
    username: str
    password: str
    scopes: List[str] = []
    ttl_minutes: Optional[int] = 15

async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()) -> Token:
    """
    OAuth2 compatible token login endpoint.
    
    Args:
        form_data: OAuth2PasswordRequestForm containing username, password, and scopes
        
    Returns:
        Token: Access token with metadata
        
    Raises:
        HTTPException: If authentication fails
    """
    # Authenticate user
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get requested scopes from form (OAuth2PasswordRequestForm.scopes)
    requested_scopes = form_data.scopes if form_data.scopes else []
    
    # Validate scopes are available and user has permission
    valid_scopes = validate_scopes_request(requested_scopes)
    user_allowed_scopes = validate_user_scopes(form_data.username, valid_scopes)
    
    # Create access token
    access_token_expires = timedelta(minutes=15)  # Default TTL
    access_token = create_access_token(
        data={"sub": form_data.username},
        expires_delta=access_token_expires,
        scopes=user_allowed_scopes
    )
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=15 * 60,  # 15 minutes in seconds
        scope=" ".join(user_allowed_scopes)
    )

async def login_with_custom_ttl(token_request: TokenRequest) -> Token:
    """
    Custom token endpoint with TTL and scope selection.
    
    Args:
        token_request: Custom token request with TTL and scopes
        
    Returns:
        Token: Access token with metadata
        
    Raises:
        HTTPException: If authentication fails
    """
    # Authenticate user
    user = authenticate_user(token_request.username, token_request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Validate scopes
    valid_scopes = validate_scopes_request(token_request.scopes)
    user_allowed_scopes = validate_user_scopes(token_request.username, valid_scopes)
    
    # Set TTL (default to 15 minutes, max 24 hours)
    ttl_minutes = min(token_request.ttl_minutes or 15, 24 * 60)
    access_token_expires = timedelta(minutes=ttl_minutes)
    
    # Create access token
    access_token = create_access_token(
        data={"sub": token_request.username},
        expires_delta=access_token_expires,
        scopes=user_allowed_scopes
    )
    
    return Token(
        access_token=access_token,
        token_type="bearer", 
        expires_in=ttl_minutes * 60,  # Convert to seconds
        scope=" ".join(user_allowed_scopes)
    )
