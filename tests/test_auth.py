"""Tests for OAuth2 authentication endpoints."""

import pytest
from fastapi.testclient import TestClient
from datetime import timedelta

from src.token_playground.main import app
from src.token_playground.auth import TokenRequest
from src.token_playground.tokens import decode_token, get_token_scopes

client = TestClient(app)

class TestTokenEndpoint:
    """Test the /token endpoint authentication."""

    def test_successful_login_admin(self):
        """Test successful login with admin user."""
        response = client.post(
            "/token",
            data={
                "username": "admin",
                "password": "secret",
                "scope": "read:data write:ingest"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "read:data" in data["scope"]
        assert "write:ingest" in data["scope"]
        
        # Verify token contains correct information
        token_scopes = get_token_scopes(data["access_token"])
        assert "read:data" in token_scopes
        assert "write:ingest" in token_scopes

    def test_successful_login_viewer(self):
        """Test successful login with viewer user (limited scopes)."""
        response = client.post(
            "/token",
            data={
                "username": "viewer",
                "password": "password",
                "scope": "read:data"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "access_token" in data
        assert data["scope"] == "read:data"
        
        # Verify token scopes
        token_scopes = get_token_scopes(data["access_token"])
        assert token_scopes == ["read:data"]

    def test_login_with_invalid_credentials(self):
        """Test login with incorrect username/password."""
        response = client.post(
            "/token",
            data={
                "username": "invalid",
                "password": "wrong",
                "scope": "read:data"
            }
        )
        
        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]

    def test_login_with_invalid_password(self):
        """Test login with valid username but wrong password."""
        response = client.post(
            "/token",
            data={
                "username": "admin",
                "password": "wrongpassword",
                "scope": "read:data"
            }
        )
        
        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]

    def test_login_request_unauthorized_scope(self):
        """Test requesting scopes the user doesn't have permission for."""
        response = client.post(
            "/token",
            data={
                "username": "viewer",  # viewer only has read:data
                "password": "password",
                "scope": "write:ingest delete:logs"  # requesting unauthorized scopes
            }
        )
        
        assert response.status_code == 200  # Should succeed but filter scopes
        data = response.json()
        
        # Should only get empty scope since viewer doesn't have write/delete
        assert data["scope"] == ""

    def test_login_no_scopes_requested(self):
        """Test login without requesting any scopes."""
        response = client.post(
            "/token",
            data={
                "username": "admin",
                "password": "secret"
                # No scope field
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["scope"] == ""  # No scopes granted

class TestCustomTokenEndpoint:
    """Test the /token/custom endpoint with TTL control."""

    def test_custom_token_with_ttl(self):
        """Test custom token endpoint with specified TTL."""
        token_request = {
            "username": "admin",
            "password": "secret",
            "scopes": ["read:data", "write:ingest"],
            "ttl_minutes": 30
        }
        
        response = client.post("/token/custom", json=token_request)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["expires_in"] == 30 * 60  # 30 minutes in seconds
        assert "read:data" in data["scope"]
        assert "write:ingest" in data["scope"]

    def test_custom_token_default_ttl(self):
        """Test custom token endpoint with default TTL."""
        token_request = {
            "username": "admin",
            "password": "secret",
            "scopes": ["read:data"]
            # No ttl_minutes specified
        }
        
        response = client.post("/token/custom", json=token_request)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["expires_in"] == 15 * 60  # Default 15 minutes

    def test_custom_token_max_ttl_limit(self):
        """Test that TTL is limited to maximum value."""
        token_request = {
            "username": "admin",
            "password": "secret",
            "scopes": ["read:data"],
            "ttl_minutes": 25 * 60  # Request 25 hours (should be limited to 24)
        }
        
        response = client.post("/token/custom", json=token_request)
        
        assert response.status_code == 200
        data = response.json()
        
        # Should be limited to 24 hours max
        assert data["expires_in"] == 24 * 60 * 60

    def test_token_contains_correct_claims(self):
        """Test that generated token contains expected JWT claims."""
        token_request = {
            "username": "writer",
            "password": "password",
            "scopes": ["read:data", "write:ingest"],
            "ttl_minutes": 20
        }
        
        response = client.post("/token/custom", json=token_request)
        
        assert response.status_code == 200
        data = response.json()
        
        # Decode token and verify claims
        payload = decode_token(data["access_token"])
        
        assert payload["sub"] == "writer"  # Subject should be username
        assert "read:data write:ingest" == payload["scope"]  # Scopes as space-separated string
        assert "exp" in payload  # Expiration time
        assert "iat" in payload  # Issued at time
        
        # Verify expiration is approximately correct (within 1 minute tolerance)
        import time
        expected_exp = int(time.time()) + (20 * 60)
        assert abs(payload["exp"] - expected_exp) < 60

class TestUserPermissions:
    """Test that users can only get scopes they're authorized for."""

    def test_admin_gets_all_requested_scopes(self):
        """Admin should get all scopes they request."""
        token_request = {
            "username": "admin",
            "password": "secret",
            "scopes": ["read:data", "write:ingest", "delete:logs"]
        }
        
        response = client.post("/token/custom", json=token_request)
        data = response.json()
        
        scopes = data["scope"].split()
        assert "read:data" in scopes
        assert "write:ingest" in scopes
        assert "delete:logs" in scopes

    def test_viewer_limited_to_read_scope(self):
        """Viewer should only get read scope even if requesting more."""
        token_request = {
            "username": "viewer",
            "password": "password",
            "scopes": ["read:data", "write:ingest", "delete:logs"]  # Request all
        }
        
        response = client.post("/token/custom", json=token_request)
        data = response.json()
        
        # Should only get read:data
        assert data["scope"] == "read:data"

    def test_writer_gets_read_and_write_scopes(self):
        """Writer should get read and write scopes but not delete."""
        token_request = {
            "username": "writer",
            "password": "password",
            "scopes": ["read:data", "write:ingest", "delete:logs"]  # Request all
        }
        
        response = client.post("/token/custom", json=token_request)
        data = response.json()
        
        scopes = data["scope"].split()
        assert "read:data" in scopes
        assert "write:ingest" in scopes
        assert "delete:logs" not in scopes  # Should not have delete permission

    def test_operator_gets_write_and_delete_but_not_read(self):
        """Operator should get write and delete scopes but not read."""
        token_request = {
            "username": "operator",
            "password": "password",
            "scopes": ["read:data", "write:ingest", "delete:logs"]  # Request all
        }
        
        response = client.post("/token/custom", json=token_request)
        data = response.json()
        
        scopes = data["scope"].split()
        assert "read:data" not in scopes  # Operator doesn't have read permission
        assert "write:ingest" in scopes
        assert "delete:logs" in scopes
