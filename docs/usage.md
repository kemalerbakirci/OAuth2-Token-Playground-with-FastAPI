# Usage Guide

This guide provides step-by-step instructions for setting up and using the OAuth2 Token Playground.

## Installation and Setup

### Prerequisites

- Python 3.11 or higher
- pip or Poetry package manager

### Option 1: Using Poetry (Recommended)

1. **Clone the repository**
```bash
git clone <repository-url>
cd OAuth2-Token-Playground-with-FastAPI
```

2. **Install Poetry** (if not already installed)
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

3. **Install dependencies**
```bash
poetry install
```

4. **Activate virtual environment**
```bash
poetry shell
```

5. **Run the application**
```bash
uvicorn src.token_playground.main:app --reload
```

### Option 2: Using pip

1. **Clone the repository**
```bash
git clone <repository-url>
cd OAuth2-Token-Playground-with-FastAPI
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
uvicorn src.token_playground.main:app --reload
```

### Verify Installation

Open your browser and navigate to:
- **Main playground**: http://localhost:8000
- **API documentation**: http://localhost:8000/docs
- **Alternative docs**: http://localhost:8000/redoc

## Using the Playground

### Step 1: Access the Interface

1. Open http://localhost:8000 in your browser
2. You'll see the OAuth2 Token Playground interface with:
   - Token generation form on the left
   - Endpoint testing section on the right
   - Demo users and learning notes below

### Step 2: Generate Your First Token

#### Quick Start with Demo Users

Click on any of the demo user cards to auto-fill the form:

**Admin User (Full Access):**
- Username: `admin`
- Password: `secret`
- Available scopes: All scopes

**Viewer User (Read Only):**
- Username: `viewer`
- Password: `password`
- Available scopes: `read:data` only

**Writer User (Read + Write):**
- Username: `writer`
- Password: `password`
- Available scopes: `read:data`, `write:ingest`

**Operator User (Write + Delete):**
- Username: `operator`
- Password: `password`
- Available scopes: `write:ingest`, `delete:logs`

#### Manual Token Generation

1. **Enter credentials** in the token form
2. **Select scopes** by checking the desired boxes:
   - `read:data` - Access to read data endpoints
   - `write:ingest` - Access to data ingestion endpoints
   - `delete:logs` - Access to log deletion endpoints
3. **Set TTL** (Time To Live) in minutes (default: 15, max: 1440)
4. **Click "Get Token"**

#### Understanding the Token Response

After successful authentication, you'll see:
- **Token metadata**: Type, expiration time, granted scopes
- **JWT token**: The actual token string (can be copied)
- **Decoded payload**: Human-readable token contents
- **Expiry countdown**: Real-time countdown to token expiration

### Step 3: Test Protected Endpoints

Once you have a valid token, the endpoint test buttons will be enabled:

#### 📖 /read Endpoint
- **Scope required**: `read:data`
- **Method**: GET
- **Purpose**: Retrieve sensor data
- **Try it**: Click "Test /read" button

#### 📝 /ingest Endpoint
- **Scope required**: `write:ingest`
- **Method**: POST
- **Purpose**: Simulate data ingestion
- **Try it**: Click "Test /ingest" button

#### 🗑️ /delete Endpoint
- **Scope required**: `delete:logs`
- **Method**: DELETE
- **Purpose**: Simulate log file deletion
- **Try it**: Click "Test /delete" button

#### 🛡️ /protected-info Endpoint
- **Scope required**: Any valid token
- **Method**: GET
- **Purpose**: Display token information
- **Try it**: Click "Test /protected-info" button

### Step 4: Observe Authorization Behavior

#### Successful Requests

When you have the required scope:
- ✅ Green success message
- JSON response with actual data
- User and scope information included

#### Failed Requests

**Missing Scope (403 Forbidden):**
- ❌ Red error message
- "Not enough permissions" error
- Specific required scope mentioned

**No Token (401 Unauthorized):**
- ❌ Red error message
- "Generate a token first" warning

**Expired Token (401 Unauthorized):**
- ⚠️ Orange warning about expiration
- "Generate a new token" instruction

## Learning Scenarios

### Scenario 1: Basic OAuth2 Flow

**Objective**: Understand the basic token generation and usage flow.

1. **Login as admin** with all scopes
2. **Generate a token** with 15-minute TTL
3. **Test all endpoints** and observe successful responses
4. **Examine the JWT payload** to understand token structure
5. **Wait for expiration** and observe failed requests

**Learning Outcomes:**
- OAuth2 password grant flow
- JWT token structure and claims
- Token lifecycle and expiration

### Scenario 2: Scope-Based Authorization

**Objective**: Learn how scopes control access to different resources.

1. **Login as viewer** (read-only user)
2. **Request all scopes** and observe scope filtering
3. **Test /read endpoint** - should succeed
4. **Test /ingest and /delete** - should fail with 403
5. **Login as admin** and test same endpoints - should all succeed

**Learning Outcomes:**
- Scope-based access control
- Principle of least privilege
- Fine-grained permissions

### Scenario 3: Token TTL and Expiration

**Objective**: Understand token lifecycle management.

1. **Generate a short-lived token** (1-2 minutes)
2. **Test endpoints immediately** - should succeed
3. **Watch the countdown timer** in the token display
4. **Wait for expiration** and test again - should fail
5. **Generate a new token** and resume testing

**Learning Outcomes:**
- Token expiration handling
- Security implications of token lifetime
- Refresh token concepts (mentioned in learning notes)

### Scenario 4: Multi-User Workflow

**Objective**: Simulate real-world multi-user scenarios.

1. **Open multiple browser tabs**
2. **Login as different users** in each tab
3. **Generate tokens with different scopes**
4. **Test same endpoints** from different users
5. **Compare responses** and access patterns

**Learning Outcomes:**
- User isolation
- Role-based access patterns
- Enterprise security models

### Scenario 5: Error Handling

**Objective**: Learn about different error conditions and responses.

1. **Try invalid credentials** - observe 401 response
2. **Request unauthorized scopes** - observe scope filtering
3. **Use malformed tokens** - observe validation errors
4. **Access endpoints without tokens** - observe 401 response
5. **Use expired tokens** - observe expiration handling

**Learning Outcomes:**
- HTTP status codes (401, 403, 422)
- Error response formats
- Security error handling

## API Testing with curl

For programmatic testing, use curl commands:

### Generate Token

```bash
# Standard OAuth2 flow
curl -X POST "http://localhost:8000/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=secret&scope=read:data write:ingest"

# Custom TTL flow
curl -X POST "http://localhost:8000/token/custom" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "secret", 
    "scopes": ["read:data", "write:ingest"],
    "ttl_minutes": 30
  }'
```

### Test Protected Endpoints

```bash
# Replace <TOKEN> with your actual JWT token

# Read data
curl -X GET "http://localhost:8000/read" \
  -H "Authorization: Bearer <TOKEN>"

# Ingest data
curl -X POST "http://localhost:8000/ingest" \
  -H "Authorization: Bearer <TOKEN>"

# Delete logs
curl -X DELETE "http://localhost:8000/delete" \
  -H "Authorization: Bearer <TOKEN>"

# Protected info
curl -X GET "http://localhost:8000/protected-info" \
  -H "Authorization: Bearer <TOKEN>"
```

## Development and Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src/token_playground

# Run specific test file
pytest tests/test_auth.py -v

# Run specific test
pytest tests/test_auth.py::TestTokenEndpoint::test_successful_login_admin -v
```

### Development Mode

For development with auto-reload:

```bash
uvicorn src.token_playground.main:app --reload --host 0.0.0.0 --port 8000
```

Additional useful flags:
- `--log-level debug` - Detailed logging
- `--access-log` - Log all requests

### Code Quality

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Type checking
mypy src/

# Linting
flake8 src/ tests/
```

## Common Issues and Solutions

### Issue: Import Errors

**Symptoms**: `ModuleNotFoundError` when running the app

**Solutions**:
1. Ensure virtual environment is activated
2. Install dependencies: `pip install -r requirements.txt`
3. Check Python path includes the project root

### Issue: Token Validation Failures

**Symptoms**: All tokens return 401 errors

**Solutions**:
1. Check system clock (JWT exp/iat validation)
2. Verify SECRET_KEY consistency
3. Check token format in Authorization header

### Issue: CORS Errors in Browser

**Symptoms**: Cross-origin request errors

**Solutions**:
1. CORS is configured to allow all origins for development
2. For production, update `allow_origins` in main.py
3. Ensure proper headers in requests

### Issue: Frontend Not Loading

**Symptoms**: 404 errors for static files

**Solutions**:
1. Verify frontend/ directory exists
2. Check static file mounting in main.py
3. Ensure files are in correct locations

## Production Deployment

### Environment Variables

Create a `.env` file for production settings:

```env
SECRET_KEY=your-secret-key-here-make-it-long-and-random
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
ENVIRONMENT=production
```

### Security Considerations

**For Production Use:**
1. **Change default secret key**
2. **Use environment variables for secrets**
3. **Enable HTTPS only**
4. **Implement rate limiting**
5. **Add request logging**
6. **Update CORS origins**
7. **Use a real user database**
8. **Implement user registration/management**

### Deployment Examples

**Docker:**
```dockerfile
FROM python:3.11-slim
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
CMD ["uvicorn", "src.token_playground.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Systemd Service:**
```ini
[Unit]
Description=OAuth2 Token Playground
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/app
ExecStart=/path/to/venv/bin/uvicorn src.token_playground.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

## Next Steps

After mastering the playground, consider:

1. **Implement refresh tokens** for longer sessions
2. **Add user registration** and profile management
3. **Integrate with real databases** (PostgreSQL, MongoDB)
4. **Add social login** (Google, GitHub OAuth)
5. **Implement rate limiting** and monitoring
6. **Add audit logging** for security compliance
7. **Create mobile app** using the same API
8. **Deploy to cloud platforms** (AWS, GCP, Azure)

## Support and Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **OAuth2 Specification**: https://tools.ietf.org/html/rfc6749
- **JWT Introduction**: https://jwt.io/introduction/
- **Python-Jose Documentation**: https://python-jose.readthedocs.io/

Happy learning with OAuth2 and JWT tokens! 🚀
