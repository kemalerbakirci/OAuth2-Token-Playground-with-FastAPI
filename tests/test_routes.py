"""Tests for protected routes with scope-based authorization."""

import pytest
from fastapi.testclient import TestClient

from src.token_playground.main import app
from src.token_playground.tokens import create_access_token

client = TestClient(app)

class TestProtectedRoutes:
    """Test protected endpoints with proper authentication."""

    def test_read_endpoint_with_correct_scope(self):
        """Test /read endpoint with valid token and read:data scope."""
        # Create token with read scope
        token = create_access_token(
            data={"sub": "testuser"},
            scopes=["read:data"]
        )
        
        response = client.get(
            "/read",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["message"] == "Successfully accessed read endpoint"
        assert "data" in data
        assert "sensor_readings" in data["data"]
        assert data["user"] == "testuser"
        assert "read:data" in data["scopes"]

    def test_ingest_endpoint_with_correct_scope(self):
        """Test /ingest endpoint with valid token and write:ingest scope."""
        token = create_access_token(
            data={"sub": "testuser"},
            scopes=["write:ingest"]
        )
        
        response = client.post(
            "/ingest",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["message"] == "Successfully accessed ingest endpoint"
        assert data["status"] == "Data ingestion simulated"
        assert "ingested_records" in data
        assert data["user"] == "testuser"

    def test_delete_endpoint_with_correct_scope(self):
        """Test /delete endpoint with valid token and delete:logs scope."""
        token = create_access_token(
            data={"sub": "testuser"},
            scopes=["delete:logs"]
        )
        
        response = client.delete(
            "/delete",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["message"] == "Successfully accessed delete endpoint"
        assert data["status"] == "Log deletion simulated"
        assert "deleted_files" in data
        assert "freed_space_mb" in data
        assert data["user"] == "testuser"

    def test_protected_info_endpoint_any_valid_token(self):
        """Test /protected-info endpoint with any valid token."""
        token = create_access_token(
            data={"sub": "testuser"},
            scopes=["read:data"]  # Any scope should work
        )
        
        response = client.get(
            "/protected-info",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "This is a protected endpoint" in data["message"]
        assert data["user_info"]["username"] == "testuser"
        assert "available_scopes" in data["user_info"]

class TestScopeAuthorization:
    """Test scope-based authorization logic."""

    def test_read_endpoint_without_read_scope(self):
        """Test /read endpoint fails without read:data scope."""
        token = create_access_token(
            data={"sub": "testuser"},
            scopes=["write:ingest"]  # Wrong scope
        )
        
        response = client.get(
            "/read",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 403
        assert "Not enough permissions" in response.json()["detail"]
        assert "read:data" in response.json()["detail"]

    def test_ingest_endpoint_without_write_scope(self):
        """Test /ingest endpoint fails without write:ingest scope."""
        token = create_access_token(
            data={"sub": "testuser"},
            scopes=["read:data"]  # Wrong scope
        )
        
        response = client.post(
            "/ingest",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 403
        assert "Not enough permissions" in response.json()["detail"]
        assert "write:ingest" in response.json()["detail"]

    def test_delete_endpoint_without_delete_scope(self):
        """Test /delete endpoint fails without delete:logs scope."""
        token = create_access_token(
            data={"sub": "testuser"},
            scopes=["read:data", "write:ingest"]  # Missing delete scope
        )
        
        response = client.delete(
            "/delete",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 403
        assert "Not enough permissions" in response.json()["detail"]
        assert "delete:logs" in response.json()["detail"]

    def test_endpoint_with_multiple_scopes(self):
        """Test that endpoints work when token has multiple scopes."""
        token = create_access_token(
            data={"sub": "admin"},
            scopes=["read:data", "write:ingest", "delete:logs"]
        )
        
        # Test all endpoints should work
        read_response = client.get("/read", headers={"Authorization": f"Bearer {token}"})
        ingest_response = client.post("/ingest", headers={"Authorization": f"Bearer {token}"})
        delete_response = client.delete("/delete", headers={"Authorization": f"Bearer {token}"})
        
        assert read_response.status_code == 200
        assert ingest_response.status_code == 200
        assert delete_response.status_code == 200

class TestTokenAuthentication:
    """Test token authentication logic."""

    def test_endpoints_without_token(self):
        """Test that endpoints require authentication token."""
        endpoints = [
            ("GET", "/read"),
            ("POST", "/ingest"),
            ("DELETE", "/delete"),
            ("GET", "/protected-info")
        ]
        
        for method, endpoint in endpoints:
            response = client.request(method, endpoint)
            assert response.status_code == 401

    def test_endpoints_with_invalid_token(self):
        """Test endpoints with invalid token."""
        invalid_token = "invalid.token.here"
        
        endpoints = [
            ("GET", "/read"),
            ("POST", "/ingest"),
            ("DELETE", "/delete"),
            ("GET", "/protected-info")
        ]
        
        for method, endpoint in endpoints:
            response = client.request(
                method, 
                endpoint,
                headers={"Authorization": f"Bearer {invalid_token}"}
            )
            assert response.status_code == 401

    def test_endpoints_with_malformed_auth_header(self):
        """Test endpoints with malformed Authorization header."""
        token = create_access_token(data={"sub": "testuser"}, scopes=["read:data"])
        
        # Test various malformed headers
        malformed_headers = [
            {"Authorization": token},  # Missing "Bearer"
            {"Authorization": f"Basic {token}"},  # Wrong auth type
            {"Authorization": "Bearer"},  # Missing token
            {"Authorization": f"Bearer {token} extra"},  # Extra content
        ]
        
        for headers in malformed_headers:
            response = client.get("/read", headers=headers)
            assert response.status_code == 401

    def test_endpoints_with_expired_token(self):
        """Test endpoints with expired token."""
        from datetime import timedelta
        
        # Create token that expires immediately
        expired_token = create_access_token(
            data={"sub": "testuser"},
            scopes=["read:data"],
            expires_delta=timedelta(seconds=-1)  # Already expired
        )
        
        response = client.get(
            "/read",
            headers={"Authorization": f"Bearer {expired_token}"}
        )
        
        assert response.status_code == 401

class TestEndpointResponseFormat:
    """Test that endpoint responses have correct format."""

    def test_read_endpoint_response_structure(self):
        """Test /read endpoint response structure."""
        token = create_access_token(data={"sub": "testuser"}, scopes=["read:data"])
        
        response = client.get("/read", headers={"Authorization": f"Bearer {token}"})
        data = response.json()
        
        # Check required fields
        assert "message" in data
        assert "data" in data
        assert "user" in data
        assert "scopes" in data
        
        # Check data structure
        assert "sensor_readings" in data["data"]
        assert isinstance(data["data"]["sensor_readings"], list)
        
        # Check sensor reading structure
        reading = data["data"]["sensor_readings"][0]
        assert "id" in reading
        assert "temperature" in reading
        assert "humidity" in reading
        assert "timestamp" in reading

    def test_ingest_endpoint_response_structure(self):
        """Test /ingest endpoint response structure."""
        token = create_access_token(data={"sub": "testuser"}, scopes=["write:ingest"])
        
        response = client.post("/ingest", headers={"Authorization": f"Bearer {token}"})
        data = response.json()
        
        # Check required fields
        assert "message" in data
        assert "status" in data
        assert "ingested_records" in data
        assert "processing_time_ms" in data
        assert "user" in data
        assert "scopes" in data

    def test_delete_endpoint_response_structure(self):
        """Test /delete endpoint response structure."""
        token = create_access_token(data={"sub": "testuser"}, scopes=["delete:logs"])
        
        response = client.delete("/delete", headers={"Authorization": f"Bearer {token}"})
        data = response.json()
        
        # Check required fields
        assert "message" in data
        assert "status" in data
        assert "deleted_files" in data
        assert "freed_space_mb" in data
        assert "user" in data
        assert "scopes" in data
        
        # Check deleted files is a list
        assert isinstance(data["deleted_files"], list)

class TestCrossEndpointScenarios:
    """Test scenarios involving multiple endpoints."""

    def test_user_workflow_with_appropriate_scopes(self):
        """Test a complete user workflow with appropriate scopes."""
        # Create tokens for different user types
        reader_token = create_access_token(
            data={"sub": "reader"},
            scopes=["read:data"]
        )
        
        writer_token = create_access_token(
            data={"sub": "writer"}, 
            scopes=["read:data", "write:ingest"]
        )
        
        admin_token = create_access_token(
            data={"sub": "admin"},
            scopes=["read:data", "write:ingest", "delete:logs"]
        )
        
        # Reader can only read
        assert client.get("/read", headers={"Authorization": f"Bearer {reader_token}"}).status_code == 200
        assert client.post("/ingest", headers={"Authorization": f"Bearer {reader_token}"}).status_code == 403
        assert client.delete("/delete", headers={"Authorization": f"Bearer {reader_token}"}).status_code == 403
        
        # Writer can read and ingest
        assert client.get("/read", headers={"Authorization": f"Bearer {writer_token}"}).status_code == 200
        assert client.post("/ingest", headers={"Authorization": f"Bearer {writer_token}"}).status_code == 200
        assert client.delete("/delete", headers={"Authorization": f"Bearer {writer_token}"}).status_code == 403
        
        # Admin can do everything
        assert client.get("/read", headers={"Authorization": f"Bearer {admin_token}"}).status_code == 200
        assert client.post("/ingest", headers={"Authorization": f"Bearer {admin_token}"}).status_code == 200
        assert client.delete("/delete", headers={"Authorization": f"Bearer {admin_token}"}).status_code == 200

    def test_same_token_multiple_requests(self):
        """Test using the same token for multiple requests."""
        token = create_access_token(
            data={"sub": "testuser"},
            scopes=["read:data", "write:ingest"]
        )
        
        headers = {"Authorization": f"Bearer {token}"}
        
        # Make multiple requests with same token
        for _ in range(5):
            read_response = client.get("/read", headers=headers)
            ingest_response = client.post("/ingest", headers=headers)
            
            assert read_response.status_code == 200
            assert ingest_response.status_code == 200
            
            # Verify user remains consistent
            assert read_response.json()["user"] == "testuser"
            assert ingest_response.json()["user"] == "testuser"
