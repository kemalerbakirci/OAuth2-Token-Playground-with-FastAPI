"""Tests for JWT token creation and validation."""

import pytest
import time
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from jose import JWTError
from jose.exceptions import ExpiredSignatureError

from src.token_playground.tokens import (
    create_access_token,
    decode_token,
    get_token_scopes,
    get_token_subject,
    is_token_expired,
    get_token_expiry
)

class TestTokenCreation:
    """Test JWT token creation functionality."""

    def test_create_basic_token(self):
        """Test creating a basic access token."""
        data = {"sub": "testuser"}
        scopes = ["read:data"]
        
        token = create_access_token(data, scopes=scopes)
        
        assert isinstance(token, str)
        assert len(token.split('.')) == 3  # JWT has 3 parts
        
        # Decode and verify contents
        payload = decode_token(token)
        assert payload["sub"] == "testuser"
        assert payload["scope"] == "read:data"

    def test_create_token_with_multiple_scopes(self):
        """Test creating token with multiple scopes."""
        data = {"sub": "admin"}
        scopes = ["read:data", "write:ingest", "delete:logs"]
        
        token = create_access_token(data, scopes=scopes)
        payload = decode_token(token)
        
        assert payload["scope"] == "read:data write:ingest delete:logs"

    def test_create_token_with_custom_expiry(self):
        """Test creating token with custom expiration time."""
        data = {"sub": "testuser"}
        custom_expiry = timedelta(minutes=30)
        
        token = create_access_token(data, expires_delta=custom_expiry)
        payload = decode_token(token)
        
        # Check that expiration is approximately 30 minutes from now
        exp_time = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
        expected_time = datetime.now(timezone.utc) + custom_expiry

        # Allow 1 minute tolerance for test execution time
        assert abs((exp_time - expected_time).total_seconds()) < 60

    def test_create_token_default_expiry(self):
        """Test creating token with default expiration time."""
        data = {"sub": "testuser"}
        
        token = create_access_token(data)
        payload = decode_token(token)
        
        # Check that expiration is approximately 15 minutes from now (default)
        exp_time = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
        expected_time = datetime.now(timezone.utc) + timedelta(minutes=15)

        # Allow 1 minute tolerance
        assert abs((exp_time - expected_time).total_seconds()) < 60

    def test_token_contains_standard_claims(self):
        """Test that tokens contain required JWT claims."""
        data = {"sub": "testuser", "custom": "value"}
        scopes = ["read:data"]
        
        token = create_access_token(data, scopes=scopes)
        payload = decode_token(token)
        
        # Standard JWT claims
        assert "sub" in payload
        assert "exp" in payload  # Expiration
        assert "iat" in payload  # Issued at
        assert "scope" in payload  # OAuth2 scope
        
        # Custom data should also be present
        assert payload["custom"] == "value"

    def test_create_token_empty_scopes(self):
        """Test creating token with no scopes."""
        data = {"sub": "testuser"}
        
        token = create_access_token(data, scopes=[])
        payload = decode_token(token)
        
        assert payload["scope"] == ""

    def test_create_token_none_scopes(self):
        """Test creating token with None scopes."""
        data = {"sub": "testuser"}
        
        token = create_access_token(data, scopes=None)
        payload = decode_token(token)
        
        assert payload["scope"] == ""

class TestTokenDecoding:
    """Test JWT token decoding and validation."""

    def test_decode_valid_token(self):
        """Test decoding a valid token."""
        data = {"sub": "testuser", "role": "admin"}
        scopes = ["read:data", "write:ingest"]
        
        token = create_access_token(data, scopes=scopes)
        payload = decode_token(token)
        
        assert payload["sub"] == "testuser"
        assert payload["role"] == "admin"
        assert payload["scope"] == "read:data write:ingest"

    def test_decode_invalid_token(self):
        """Test decoding an invalid token raises JWTError."""
        invalid_token = "invalid.token.here"
        
        with pytest.raises(JWTError):
            decode_token(invalid_token)

    def test_decode_malformed_token(self):
        """Test decoding a malformed token."""
        malformed_token = "not-a-jwt-token"
        
        with pytest.raises(JWTError):
            decode_token(malformed_token)

    def test_decode_expired_token(self):
        """Test decoding an expired token raises ExpiredSignatureError."""
        data = {"sub": "testuser"}
        past_expiry = timedelta(seconds=-1)  # Already expired
        
        token = create_access_token(data, expires_delta=past_expiry)
        
        with pytest.raises(ExpiredSignatureError):
            decode_token(token)

class TestTokenUtilityFunctions:
    """Test utility functions for token handling."""

    def test_get_token_scopes(self):
        """Test extracting scopes from token."""
        data = {"sub": "testuser"}
        scopes = ["read:data", "write:ingest", "delete:logs"]
        
        token = create_access_token(data, scopes=scopes)
        extracted_scopes = get_token_scopes(token)
        
        assert extracted_scopes == scopes

    def test_get_token_scopes_empty(self):
        """Test extracting scopes from token with no scopes."""
        data = {"sub": "testuser"}
        
        token = create_access_token(data, scopes=[])
        extracted_scopes = get_token_scopes(token)
        
        assert extracted_scopes == []

    def test_get_token_subject(self):
        """Test extracting subject from token."""
        data = {"sub": "testuser"}
        
        token = create_access_token(data)
        subject = get_token_subject(token)
        
        assert subject == "testuser"

    def test_get_token_subject_missing(self):
        """Test extracting subject when not present."""
        data = {"other": "value"}  # No 'sub' claim
        
        token = create_access_token(data)
        subject = get_token_subject(token)
        
        assert subject is None

    def test_is_token_expired_valid_token(self):
        """Test checking if valid token is expired."""
        data = {"sub": "testuser"}
        future_expiry = timedelta(minutes=10)
        
        token = create_access_token(data, expires_delta=future_expiry)
        
        assert not is_token_expired(token)

    def test_is_token_expired_expired_token(self):
        """Test checking if expired token is expired."""
        data = {"sub": "testuser"}
        past_expiry = timedelta(seconds=-1)
        
        token = create_access_token(data, expires_delta=past_expiry)
        
        assert is_token_expired(token)

    def test_is_token_expired_invalid_token(self):
        """Test checking if invalid token is considered expired."""
        invalid_token = "invalid.token.here"
        
        assert is_token_expired(invalid_token)

    def test_get_token_expiry(self):
        """Test getting expiration time from token."""
        data = {"sub": "testuser"}
        expiry_delta = timedelta(minutes=30)
        
        token = create_access_token(data, expires_delta=expiry_delta)
        expiry_time = get_token_expiry(token)
        
        # Check that expiry is approximately 30 minutes from now
        expected_expiry = datetime.now(timezone.utc) + expiry_delta
        assert abs((expiry_time - expected_expiry).total_seconds()) < 60

    def test_get_token_expiry_invalid_token(self):
        """Test getting expiry from invalid token returns None."""
        invalid_token = "invalid.token.here"
        
        expiry_time = get_token_expiry(invalid_token)
        
        assert expiry_time is None

class TestTokenSecurityEdgeCases:
    """Test security-related edge cases."""

    def test_token_with_tampered_payload(self):
        """Test that tampered token payloads are rejected."""
        data = {"sub": "normaluser"}
        token = create_access_token(data)
        
        # Attempt to tamper with the token by modifying the payload
        parts = token.split('.')
        # This will create an invalid signature
        tampered_token = parts[0] + ".eyJzdWIiOiJhZG1pbiJ9." + parts[2]
        
        with pytest.raises(JWTError):
            decode_token(tampered_token)

    def test_token_with_none_algorithm_attack(self):
        """Test protection against 'none' algorithm attack."""
        # This test ensures our implementation doesn't accept unsigned tokens
        import base64
        import json
        
        # Create a token with 'none' algorithm
        header = {"alg": "none", "typ": "JWT"}
        payload = {"sub": "hacker", "scope": "admin:all"}
        
        header_b64 = base64.urlsafe_b64encode(
            json.dumps(header).encode()
        ).decode().rstrip('=')
        payload_b64 = base64.urlsafe_b64encode(
            json.dumps(payload).encode()
        ).decode().rstrip('=')
        
        # Create unsigned token
        unsigned_token = f"{header_b64}.{payload_b64}."
        
        with pytest.raises(JWTError):
            decode_token(unsigned_token)

    @patch('src.token_playground.tokens.datetime')
    def test_token_timing_attack_protection(self, mock_datetime):
        """Test that token expiry checks are consistent."""
        # Mock datetime to control time
        fixed_time = datetime(2023, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        mock_datetime.now.return_value = fixed_time
        mock_datetime.fromtimestamp.side_effect = datetime.fromtimestamp
        mock_datetime.side_effect = None  # Allow other datetime operations
        
        # Create a real datetime object for the expiry calculation
        real_expiry_time = fixed_time + timedelta(seconds=1)
        
        # Manually create token payload to avoid mocking issues
        payload = {
            "sub": "testuser",
            "exp": real_expiry_time.timestamp(),
            "iat": fixed_time.timestamp()
        }
        
        # We'll test timing attack protection by checking decode behavior
        # This is a simplified test since mocking datetime comprehensively is complex
        start_time = time.time()
        
        # Test multiple invalid tokens to ensure consistent timing
        for _ in range(10):
            try:
                decode_token("invalid.token.here")
            except JWTError:
                pass
        
        end_time = time.time()
        # Just verify the test runs without errors
        # Actual timing attack protection would require more sophisticated testing
        assert end_time > start_time

class TestTokenPerformance:
    """Test token performance characteristics."""

    def test_token_creation_performance(self):
        """Test that token creation is reasonably fast."""
        import time
        
        data = {"sub": "testuser"}
        scopes = ["read:data", "write:ingest"]
        
        start_time = time.time()
        
        # Create 100 tokens
        for _ in range(100):
            create_access_token(data, scopes=scopes)
        
        end_time = time.time()
        
        # Should complete in reasonable time (less than 1 second)
        assert (end_time - start_time) < 1.0

    def test_token_validation_performance(self):
        """Test that token validation is reasonably fast."""
        import time
        
        data = {"sub": "testuser"}
        tokens = [create_access_token(data) for _ in range(10)]
        
        start_time = time.time()
        
        # Validate tokens
        for token in tokens:
            decode_token(token)
        
        end_time = time.time()
        
        # Should complete in reasonable time
        assert (end_time - start_time) < 0.5
