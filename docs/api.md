# API Documentation

This document provides detailed information about the OAuth2 Token Playground API endpoints.

## Base URL

When running locally: `http://localhost:8000`

## Authentication

The API uses OAuth2 with JWT tokens for authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

## Endpoints

### Authentication Endpoints

#### POST /token

Standard OAuth2 token endpoint compatible with OAuth2PasswordRequestForm.

**Request Format:**
```bash
curl -X POST "http://localhost:8000/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=secret&scope=read:data write:ingest"
```

**Parameters:**
- `username` (string, required): User's username
- `password` (string, required): User's password  
- `scope` (string, optional): Space-separated list of requested scopes

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 900,
  "scope": "read:data write:ingest"
}
```

#### POST /token/custom

Custom token endpoint with additional TTL control.

**Request Format:**
```bash
curl -X POST "http://localhost:8000/token/custom" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "secret",
    "scopes": ["read:data", "write:ingest"],
    "ttl_minutes": 30
  }'
```

**Request Body:**
```json
{
  "username": "string",
  "password": "string", 
  "scopes": ["string"],
  "ttl_minutes": 30
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "scope": "read:data write:ingest"
}
```

### Protected Endpoints

#### GET /read

Read data endpoint - requires `read:data` scope.

**Request:**
```bash
curl -X GET "http://localhost:8000/read" \
  -H "Authorization: Bearer <token>"
```

**Response:**
```json
{
  "message": "Successfully accessed read endpoint",
  "data": {
    "sensor_readings": [
      {
        "id": 1,
        "temperature": 23.5,
        "humidity": 65.2,
        "timestamp": "2025-08-11T10:00:00Z"
      },
      {
        "id": 2,
        "temperature": 24.1,
        "humidity": 63.8,
        "timestamp": "2025-08-11T10:15:00Z"
      }
    ]
  },
  "user": "admin",
  "scopes": ["read:data", "write:ingest"]
}
```

#### POST /ingest

Data ingestion endpoint - requires `write:ingest` scope.

**Request:**
```bash
curl -X POST "http://localhost:8000/ingest" \
  -H "Authorization: Bearer <token>"
```

**Response:**
```json
{
  "message": "Successfully accessed ingest endpoint",
  "status": "Data ingestion simulated",
  "ingested_records": 150,
  "processing_time_ms": 245,
  "user": "admin", 
  "scopes": ["read:data", "write:ingest"]
}
```

#### DELETE /delete

Log deletion endpoint - requires `delete:logs` scope.

**Request:**
```bash
curl -X DELETE "http://localhost:8000/delete" \
  -H "Authorization: Bearer <token>"
```

**Response:**
```json
{
  "message": "Successfully accessed delete endpoint",
  "status": "Log deletion simulated",
  "deleted_files": [
    "app.log.2025-08-10",
    "error.log.2025-08-09",
    "access.log.2025-08-08"
  ],
  "freed_space_mb": 125.7,
  "user": "admin",
  "scopes": ["read:data", "write:ingest", "delete:logs"]
}
```

#### GET /protected-info

General protected endpoint - requires any valid token.

**Request:**
```bash
curl -X GET "http://localhost:8000/protected-info" \
  -H "Authorization: Bearer <token>"
```

**Response:**
```json
{
  "message": "This is a protected endpoint accessible with any valid token",
  "user_info": {
    "username": "admin",
    "available_scopes": ["read:data", "write:ingest", "delete:logs"],
    "token_issued_at": 1691753400,
    "token_expires_at": 1691754300
  }
}
```

### Information Endpoints

#### GET /info/scopes

Get information about available scopes.

**Request:**
```bash
curl -X GET "http://localhost:8000/info/scopes"
```

**Response:**
```json
{
  "available_scopes": {
    "read:data": "Read access to data endpoints",
    "write:ingest": "Write access to data ingestion endpoints",
    "delete:logs": "Permission to delete log files and records"
  },
  "total_scopes": 3
}
```

#### GET /info/users

Get information about demo users.

**Request:**
```bash
curl -X GET "http://localhost:8000/info/users"
```

**Response:**
```json
{
  "demo_users": {
    "admin": {
      "full_name": "System Administrator",
      "scopes": ["read:data", "write:ingest", "delete:logs"]
    },
    "viewer": {
      "full_name": "Data Viewer", 
      "scopes": ["read:data"]
    },
    "writer": {
      "full_name": "Data Writer",
      "scopes": ["read:data", "write:ingest"]
    },
    "operator": {
      "full_name": "System Operator",
      "scopes": ["write:ingest", "delete:logs"]
    }
  },
  "note": "These are demo accounts for educational purposes only"
}
```

#### GET /health

Health check endpoint.

**Request:**
```bash
curl -X GET "http://localhost:8000/health"
```

**Response:**
```json
{
  "status": "healthy",
  "service": "OAuth2 Token Playground",
  "version": "0.1.0"
}
```

## Available Scopes

| Scope | Description | Required For |
|-------|-------------|--------------|
| `read:data` | Read access to data endpoints | `/read` |
| `write:ingest` | Write access to data ingestion | `/ingest` |
| `delete:logs` | Permission to delete log files | `/delete` |

## Demo Users

| Username | Password | Available Scopes |
|----------|----------|------------------|
| `admin` | `secret` | All scopes |
| `viewer` | `password` | `read:data` only |
| `writer` | `password` | `read:data`, `write:ingest` |
| `operator` | `password` | `write:ingest`, `delete:logs` |

## Error Codes

### 401 Unauthorized

Returned when:
- No Authorization header is provided
- Invalid or malformed JWT token
- Expired JWT token

```json
{
  "detail": "Could not validate credentials"
}
```

### 403 Forbidden  

Returned when:
- Valid token but insufficient scopes for the endpoint

```json
{
  "detail": "Not enough permissions. Required scope: read:data"
}
```

### 422 Validation Error

Returned when:
- Invalid request body format
- Missing required fields

```json
{
  "detail": [
    {
      "loc": ["body", "username"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

## JWT Token Structure

The JWT tokens contain the following claims:

```json
{
  "sub": "username",
  "scope": "read:data write:ingest",
  "exp": 1691754300,
  "iat": 1691753400
}
```

**Claims:**
- `sub`: Subject (username)
- `scope`: Space-separated list of granted scopes
- `exp`: Expiration time (Unix timestamp)
- `iat`: Issued at time (Unix timestamp)

## Rate Limiting

Currently no rate limiting is implemented. In production, consider implementing rate limiting for the token endpoints.

## Frontend Integration

Use the Fetch API to interact with the endpoints:

```javascript
// Get token
const tokenResponse = await fetch('/token/custom', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    username: 'admin',
    password: 'secret',
    scopes: ['read:data'],
    ttl_minutes: 15
  })
});

const tokenData = await tokenResponse.json();

// Use token for protected endpoints
const dataResponse = await fetch('/read', {
  headers: {
    'Authorization': `Bearer ${tokenData.access_token}`
  }
});
```

## Interactive Documentation

- **Swagger UI**: `/docs` - Interactive API documentation
- **ReDoc**: `/redoc` - Alternative API documentation format

Both interfaces allow you to test the API endpoints directly from the browser.
