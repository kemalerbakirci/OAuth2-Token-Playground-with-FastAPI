# Architecture Overview

This document describes the architecture and design of the OAuth2 Token Playground application.

## System Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│                 │     │                 │     │                 │
│   Frontend      │────▶│   FastAPI       │────▶│   JWT Token     │
│   (HTML/JS)     │     │   Backend       │     │   Validation    │
│                 │     │                 │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
        │                         │                         │
        │                         ▼                         │
        │               ┌─────────────────┐                 │
        │               │                 │                 │
        └──────────────▶│   Protected     │◀────────────────┘
                        │   Endpoints     │
                        │                 │
                        └─────────────────┘
```

## Component Overview

### 1. Frontend Layer (`/frontend`)

**Files:**
- `index.html` - Main UI interface
- `playground.js` - Client-side logic
- `styles.css` - Visual styling

**Responsibilities:**
- User authentication form
- Token request and storage
- Protected endpoint testing
- Response visualization
- Educational content display

**Key Features:**
- Form-based token generation
- Real-time token expiry tracking
- Interactive endpoint testing
- JWT payload decoding (client-side)
- Demo user quick-fill functionality

### 2. Backend Layer (`/src/token_playground`)

#### Main Application (`main.py`)

**Responsibilities:**
- FastAPI app initialization
- Route registration
- Static file serving
- CORS configuration
- Homepage template rendering

**Key Endpoints:**
- `/` - Serve frontend interface
- `/token` - OAuth2 standard token endpoint
- `/token/custom` - Custom token with TTL control
- `/info/*` - Information endpoints

#### Authentication Module (`auth.py`)

**Classes:**
- `Token` - Token response model
- `TokenRequest` - Custom token request model

**Functions:**
- `login_for_access_token()` - Standard OAuth2 flow
- `login_with_custom_ttl()` - Extended token generation

**Key Features:**
- OAuth2PasswordRequestForm compatibility
- Scope validation and filtering
- TTL control with limits
- User permission validation

#### Token Management (`tokens.py`)

**Core Functions:**
- `create_access_token()` - JWT generation
- `decode_token()` - JWT validation
- `get_token_scopes()` - Scope extraction
- `get_token_subject()` - Username extraction
- `is_token_expired()` - Expiry checking

**Security Features:**
- HMAC-SHA256 signing
- Configurable expiration
- Standard JWT claims (sub, exp, iat, scope)
- Tamper protection

#### Route Protection (`routes.py`)

**Protected Endpoints:**
- `/read` - Requires `read:data`
- `/ingest` - Requires `write:ingest`
- `/delete` - Requires `delete:logs`
- `/protected-info` - Requires valid token

**Authorization Logic:**
- Dependency injection for scope checking
- Bearer token extraction
- Fine-grained permission control
- Detailed error responses

#### User Management (`users.py`)

**Mock User Database:**
```python
USERS_DB = {
    "admin": {"password": "secret", "scopes": ["read:data", "write:ingest", "delete:logs"]},
    "viewer": {"password": "password", "scopes": ["read:data"]},
    "writer": {"password": "password", "scopes": ["read:data", "write:ingest"]},
    "operator": {"password": "password", "scopes": ["write:ingest", "delete:logs"]}
}
```

**Functions:**
- `authenticate_user()` - Credential validation
- `get_user_scopes()` - Permission retrieval
- `validate_user_scopes()` - Scope authorization

#### Scope Management (`scopes.py`)

**Available Scopes:**
- `read:data` - Data reading permissions
- `write:ingest` - Data ingestion permissions
- `delete:logs` - Log deletion permissions

**Functions:**
- `validate_scope_in_token()` - Token scope checking
- `validate_scopes_request()` - Request scope validation
- `get_scope_description()` - Human-readable descriptions

## Authentication Flow

```
1. User Submits Credentials
   ├── Username/Password
   ├── Requested Scopes
   └── TTL (optional)
           │
           ▼
2. Credential Validation
   ├── Check username/password
   ├── Validate requested scopes
   └── Filter by user permissions
           │
           ▼
3. JWT Token Generation
   ├── Create payload with claims
   ├── Set expiration time
   ├── Sign with secret key
   └── Return token + metadata
           │
           ▼
4. Token Usage
   ├── Include in Authorization header
   ├── Extract and validate token
   ├── Check scope requirements
   └── Allow/deny access
```

## Authorization Flow

```
1. Request to Protected Endpoint
           │
           ▼
2. Extract Bearer Token
   ├── Parse Authorization header
   ├── Validate format
   └── Extract JWT token
           │
           ▼
3. Token Validation
   ├── Verify signature
   ├── Check expiration
   ├── Extract claims
   └── Get user/scopes
           │
           ▼
4. Scope Authorization
   ├── Check required scope
   ├── Validate against token scopes
   └── Allow/deny access
           │
           ▼
5. Response
   ├── 200: Success with data
   ├── 401: Invalid/expired token
   └── 403: Insufficient scopes
```

## Data Flow

### Token Generation

```
Frontend Form → POST /token/custom → User Validation → Scope Filtering → JWT Creation → Response
```

### Protected Endpoint Access

```
Frontend Request → Authorization Header → Token Validation → Scope Check → Endpoint Logic → Response
```

## Security Architecture

### JWT Security

**Signature Algorithm:** HMAC-SHA256
**Secret Key:** Configurable (environment variable recommended)
**Token Structure:**
```
Header.Payload.Signature
```

**Claims Validation:**
- `sub` (subject): Username identification
- `exp` (expiration): Prevents replay attacks
- `iat` (issued at): Token lifecycle tracking
- `scope`: Fine-grained permissions

### Scope-Based Authorization

**Three-Layer Security:**
1. **Authentication**: Valid JWT token required
2. **Authorization**: Specific scopes required per endpoint
3. **User Permissions**: Users can only request authorized scopes

**Scope Enforcement:**
```python
@router.get("/read")
async def read_data(current_user: Dict = Depends(require_read_scope)):
    # Endpoint logic here
```

### Security Considerations

**Implemented:**
- JWT signature validation
- Token expiration checking
- Scope-based authorization
- Input validation
- CORS configuration

**Production Recommendations:**
- Use environment variables for secrets
- Implement rate limiting
- Add request logging
- Use HTTPS only
- Implement token refresh mechanism
- Add user session management

## Error Handling

### HTTP Status Codes

- **200**: Successful request
- **401**: Authentication failed (invalid/expired token)
- **403**: Authorization failed (insufficient scopes)
- **422**: Validation error (malformed request)

### Error Response Format

```json
{
  "detail": "Error description",
  "type": "error_type" // Optional
}
```

## Testing Architecture

### Test Structure

```
tests/
├── test_auth.py      # Authentication endpoint tests
├── test_tokens.py    # JWT token handling tests
└── test_routes.py    # Protected route tests
```

### Test Categories

**Unit Tests:**
- Token creation/validation
- Scope validation logic
- User authentication

**Integration Tests:**
- End-to-end authentication flow
- Protected endpoint access
- Error handling

**Security Tests:**
- Token tampering protection
- Expired token handling
- Scope bypass attempts

## Deployment Architecture

### Development

```
uvicorn src.token_playground.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Considerations

**Web Server:**
- Nginx/Apache reverse proxy
- SSL/TLS termination
- Static file serving

**Application Server:**
- Gunicorn/Uvicorn workers
- Environment-based configuration
- Health check endpoints

**Security:**
- Environment variable secrets
- Rate limiting middleware
- Request/response logging
- Security headers

## Extension Points

### Adding New Scopes

1. Update `scopes.py` with new scope definitions
2. Create corresponding route protection functions
3. Add scope to user permissions as needed
4. Update frontend scope selection
5. Add tests for new scope behavior

### Adding New Endpoints

1. Create endpoint function in `routes.py`
2. Apply appropriate scope dependencies
3. Add route to router
4. Update API documentation
5. Add frontend testing capability

### Customizing User Storage

1. Replace `users.py` mock database
2. Implement database/external auth integration
3. Update authentication functions
4. Maintain scope validation interface

This architecture provides a solid foundation for learning OAuth2 concepts while remaining extensible for real-world applications.
