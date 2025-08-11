"""OAuth2 Token Playground - JWT token creation and validation."""

from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

from jose import JWTError, jwt
from jose.exceptions import ExpiredSignatureError

# Secret key for JWT signing (in production, use environment variable)
SECRET_KEY = "your-secret-key-change-this-in-production"
ALGORITHM = "HS256"
DEFAULT_ACCESS_TOKEN_EXPIRE_MINUTES = 15

def create_access_token(
    data: Dict, 
    expires_delta: Optional[timedelta] = None, 
    scopes: List[str] = None
) -> str:
    """
    Create a JWT access token with claims.
    
    Args:
        data: The data to encode in the token (typically contains 'sub' for subject)
        expires_delta: Custom expiration time, defaults to 15 minutes
        scopes: List of scopes to include in the token
        
    Returns:
        str: The encoded JWT token
    """
    to_encode = data.copy()
    
    # Set expiration
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=DEFAULT_ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # Add standard JWT claims
    to_encode.update({
        "exp": expire,  # Expiration time
        "iat": datetime.now(timezone.utc),  # Issued at time
        "scope": " ".join(scopes) if scopes else ""  # OAuth2 scope format
    })
    
    # Create and return the JWT
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_token(token: str) -> Dict:
    """
    Decode and validate a JWT token.
    
    Args:
        token: The JWT token to decode
        
    Returns:
        Dict: The decoded token payload
        
    Raises:
        JWTError: If token is invalid
        ExpiredSignatureError: If token has expired
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except ExpiredSignatureError:
        raise ExpiredSignatureError("Token has expired")
    except JWTError as e:
        raise JWTError(f"Invalid token: {str(e)}")

def get_token_scopes(token: str) -> List[str]:
    """
    Extract scopes from a JWT token.
    
    Args:
        token: The JWT token
        
    Returns:
        List[str]: List of scopes from the token
        
    Raises:
        JWTError: If token is invalid or expired
    """
    payload = decode_token(token)
    scope_string = payload.get("scope", "")
    return scope_string.split() if scope_string else []

def get_token_subject(token: str) -> Optional[str]:
    """
    Extract the subject (username) from a JWT token.
    
    Args:
        token: The JWT token
        
    Returns:
        str: The subject/username from the token
        
    Raises:
        JWTError: If token is invalid or expired
    """
    payload = decode_token(token)
    return payload.get("sub")

def is_token_expired(token: str) -> bool:
    """
    Check if a token is expired without raising an exception.
    
    Args:
        token: The JWT token to check
        
    Returns:
        bool: True if expired, False if valid
    """
    try:
        decode_token(token)
        return False
    except ExpiredSignatureError:
        return True
    except JWTError:
        return True  # Consider invalid tokens as "expired"

def get_token_expiry(token: str) -> Optional[datetime]:
    """
    Get the expiration time of a token.
    
    Args:
        token: The JWT token
        
    Returns:
        datetime: The expiration time, or None if token is invalid
    """
    try:
        payload = decode_token(token)
        exp_timestamp = payload.get("exp")
        return datetime.fromtimestamp(exp_timestamp, tz=timezone.utc) if exp_timestamp else None
    except JWTError:
        return None
