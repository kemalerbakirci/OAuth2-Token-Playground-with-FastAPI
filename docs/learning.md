# Learning Resources

This document provides additional learning resources and deep-dive explanations for OAuth2 and JWT concepts demonstrated in the playground.

## OAuth2 Fundamentals

### What is OAuth2?

OAuth2 (Open Authorization 2.0) is an authorization framework that enables applications to obtain limited access to user accounts. It works by delegating user authentication to a service that hosts the user account and authorizing third-party applications to access that account.

### Key Concepts

**Authorization vs Authentication:**
- **Authentication**: "Who are you?" (Identity verification)
- **Authorization**: "What can you do?" (Permission verification)

**OAuth2 Roles:**
- **Resource Owner**: The user who owns the data
- **Client**: The application requesting access
- **Authorization Server**: Issues tokens after authentication
- **Resource Server**: Hosts protected resources

### Grant Types

Our playground demonstrates the **Password Grant** flow:

1. Client sends username/password to authorization server
2. Authorization server validates credentials
3. Server returns access token with scopes
4. Client uses token to access protected resources

**Other Grant Types** (not implemented in playground):
- Authorization Code Grant (most secure)
- Client Credentials Grant (machine-to-machine)
- Implicit Grant (deprecated)
- Refresh Token Grant

## JWT (JSON Web Tokens)

### Structure

JWTs consist of three parts separated by dots:
```
header.payload.signature
```

**Header:**
```json
{
  "alg": "HS256",
  "typ": "JWT"
}
```

**Payload (Claims):**
```json
{
  "sub": "admin",
  "scope": "read:data write:ingest",
  "exp": 1691754300,
  "iat": 1691753400
}
```

**Signature:**
```
HMACSHA256(
  base64UrlEncode(header) + "." +
  base64UrlEncode(payload),
  secret
)
```

### Standard Claims

- `sub` (Subject): Identifies the principal (usually user ID)
- `exp` (Expiration): When the token expires
- `iat` (Issued At): When the token was issued
- `aud` (Audience): Intended recipient of the token
- `iss` (Issuer): Who issued the token

### Custom Claims

Our implementation uses:
- `scope`: OAuth2 scopes for authorization

## Scope-Based Authorization

### Concept

Scopes provide fine-grained access control by defining specific permissions. Instead of "all or nothing" access, users can be granted only the permissions they need.

### Our Scope Design

```
read:data     → Can read sensor data
write:ingest  → Can submit new data
delete:logs   → Can delete log files
```

**Scope Naming Convention:**
- `action:resource` format
- Clear, descriptive names
- Hierarchical when appropriate

### Implementation Patterns

**Middleware Approach:**
```python
@app.middleware("http")
async def scope_middleware(request, call_next):
    # Check scopes here
    pass
```

**Dependency Injection** (our approach):
```python
@router.get("/read")
async def read_data(user: User = Depends(require_read_scope)):
    pass
```

**Decorator Pattern:**
```python
@require_scopes("read:data")
def read_data():
    pass
```

## Security Considerations

### Token Security

**Advantages of JWTs:**
- Self-contained (no database lookup needed)
- Stateless (scalable)
- Cross-domain friendly
- Tamper-evident (signature verification)

**Disadvantages of JWTs:**
- Cannot be revoked easily
- Size overhead for simple use cases
- No built-in refresh mechanism

### Best Practices

**Token Lifecycle:**
- Short expiration times (15-60 minutes)
- Implement refresh tokens for longer sessions
- Secure token storage (httpOnly cookies for web)

**Secret Management:**
- Use strong, random secrets
- Rotate secrets periodically
- Use environment variables
- Consider key management services

**Scope Design:**
- Principle of least privilege
- Clear scope boundaries
- Document scope meanings
- Version scopes when needed

## Real-World Patterns

### Microservices Architecture

In a microservices environment:

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Auth      │    │   Data      │    │   Reports   │
│   Service   │    │   Service   │    │   Service   │
│             │    │             │    │             │
│ Issues      │────│ Validates   │────│ Validates   │
│ JWT tokens  │    │ JWT tokens  │    │ JWT tokens  │
└─────────────┘    └─────────────┘    └─────────────┘
```

Each service validates JWTs independently using the shared secret.

### API Gateway Pattern

```
Client → API Gateway → [JWT Validation] → Backend Services
```

The gateway handles authentication/authorization centrally.

### Database Integration

Replace mock users with real database:

```python
async def authenticate_user(username: str, password: str):
    user = await db.fetch_user(username)
    if user and verify_password(password, user.hashed_password):
        return user
    return None
```

## Advanced Topics

### Refresh Tokens

Extend session duration without re-authentication:

```python
class RefreshToken:
    access_token: str
    refresh_token: str
    expires_in: int

def refresh_access_token(refresh_token: str) -> RefreshToken:
    # Validate refresh token
    # Issue new access token
    # Optionally rotate refresh token
    pass
```

### Token Revocation

Implement token blacklisting:

```python
# Redis-based blacklist
async def revoke_token(token: str):
    redis.setex(f"blacklist:{token}", ttl, "revoked")

async def is_token_revoked(token: str) -> bool:
    return redis.exists(f"blacklist:{token}")
```

### PKCE (Proof Key for Code Exchange)

For public clients (SPAs, mobile apps):

```python
# Generate code verifier and challenge
code_verifier = base64url_encode(random_bytes(32))
code_challenge = base64url_encode(sha256(code_verifier))

# Include in authorization request
params = {
    "code_challenge": code_challenge,
    "code_challenge_method": "S256"
}
```

### OpenID Connect

Layer on top of OAuth2 for identity:

```python
# ID Token (in addition to access token)
id_token_payload = {
    "sub": "user123",
    "name": "John Doe", 
    "email": "john@example.com",
    "aud": "your-app-id",
    "iss": "https://your-auth-server.com"
}
```

## Industry Standards

### OAuth2.1 (Draft)

Upcoming standard that:
- Removes implicit grant
- Requires PKCE for public clients
- Recommends shorter token lifetimes
- Clarifies security recommendations

### RFC 8693 - Token Exchange

Standard for exchanging tokens:
```
POST /token
grant_type=urn:ietf:params:oauth:grant-type:token-exchange
&subject_token=ACCESS_TOKEN
&subject_token_type=urn:ietf:params:oauth:token-type:access_token
```

### RFC 7662 - Token Introspection

Standard for checking token validity:
```
POST /introspect
token=ACCESS_TOKEN

Response:
{
  "active": true,
  "scope": "read write",
  "username": "john",
  "exp": 1419356238
}
```

## Testing Strategies

### Unit Testing

Test components in isolation:
```python
def test_token_creation():
    token = create_access_token({"sub": "user"})
    payload = decode_token(token)
    assert payload["sub"] == "user"
```

### Integration Testing

Test complete flows:
```python
def test_auth_flow():
    # Login
    response = client.post("/token", data=credentials)
    token = response.json()["access_token"]
    
    # Use token
    response = client.get("/protected", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
```

### Security Testing

Test security boundaries:
```python
def test_expired_token():
    expired_token = create_expired_token()
    response = client.get("/protected", headers={"Authorization": f"Bearer {expired_token}"})
    assert response.status_code == 401

def test_insufficient_scope():
    token = create_token_with_scope("read")
    response = client.post("/write", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403
```

## Performance Considerations

### Token Validation Performance

**Local Validation** (our approach):
- Fast (no network calls)
- Stateless
- Cannot be revoked

**Remote Validation**:
- Slower (network call required)
- Can be revoked
- Centralized control

### Caching Strategies

Cache public keys for signature verification:
```python
@lru_cache(maxsize=10)
def get_public_key(key_id: str):
    # Fetch from JWKS endpoint
    pass
```

### Load Testing

Test token throughput:
```bash
# Generate many tokens
for i in {1..1000}; do
    curl -X POST /token -d "username=user$i&password=pass"
done

# Test validation performance
for i in {1..1000}; do
    curl -H "Authorization: Bearer $TOKEN" /protected
done
```

## Monitoring and Observability

### Metrics to Track

**Authentication:**
- Login success/failure rates
- Token generation rate
- Invalid token attempts

**Authorization:**
- Scope usage patterns
- 403 error rates
- Endpoint access patterns

**Performance:**
- Token validation latency
- Authentication latency
- Database query performance

### Logging Examples

```python
logger.info(
    "Token generated",
    extra={
        "user": username,
        "scopes": scopes,
        "ttl_minutes": ttl,
        "ip_address": request.client.host
    }
)

logger.warning(
    "Insufficient scope",
    extra={
        "user": current_user,
        "required_scope": required_scope,
        "user_scopes": user_scopes,
        "endpoint": request.url.path
    }
)
```

## Deployment Patterns

### Blue-Green Deployment

For zero-downtime secret rotation:

1. Deploy new version with new secret
2. Old tokens still work (old secret)
3. Stop issuing with old secret
4. Wait for old tokens to expire
5. Remove old secret support

### Secret Rotation

Automated secret rotation:
```python
# Support multiple secrets during rotation
SECRETS = [
    os.getenv("JWT_SECRET_CURRENT"),
    os.getenv("JWT_SECRET_PREVIOUS")  # For validation only
]

def decode_token_with_rotation(token: str):
    for secret in SECRETS:
        try:
            return jwt.decode(token, secret, algorithms=["HS256"])
        except JWTError:
            continue
    raise JWTError("Invalid token")
```

## Common Pitfalls

### Security Pitfalls

1. **Storing secrets in code**
2. **Using weak secrets**
3. **Long token lifetimes**
4. **Not validating token expiration**
5. **Insufficient scope granularity**

### Implementation Pitfalls

1. **Not handling token expiration gracefully**
2. **Hardcoding scopes in multiple places**
3. **Not testing edge cases**
4. **Poor error messages**
5. **Not logging security events**

### Performance Pitfalls

1. **Database calls for every request**
2. **Not caching public keys**
3. **Overly complex scope logic**
4. **Not using connection pooling**
5. **Synchronous token validation**

## Further Reading

### Specifications
- [RFC 6749 - OAuth 2.0](https://tools.ietf.org/html/rfc6749)
- [RFC 7519 - JSON Web Token](https://tools.ietf.org/html/rfc7519)
- [RFC 7662 - Token Introspection](https://tools.ietf.org/html/rfc7662)
- [RFC 8693 - Token Exchange](https://tools.ietf.org/html/rfc8693)

### Books
- "OAuth 2 in Action" by Justin Richer
- "API Security in Action" by Neil Madden
- "Microservices Security in Action" by Prabath Siriwardena

### Online Resources
- [OAuth.com](https://www.oauth.com/) - Comprehensive OAuth guide
- [JWT.io](https://jwt.io/) - JWT introduction and debugger
- [Auth0 Blog](https://auth0.com/blog/) - Identity and security articles
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)

### Tools
- [Postman](https://www.postman.com/) - API testing
- [Insomnia](https://insomnia.rest/) - API client
- [JWT Debugger](https://jwt.io/) - Token inspection
- [OAuth Debugger](https://oauthdebugger.com/) - OAuth flow testing

This playground provides a solid foundation for understanding these concepts. Experiment with the code, try different scenarios, and gradually build more complex authentication systems! 🎓
