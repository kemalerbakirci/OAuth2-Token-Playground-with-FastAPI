# OAuth2 Token Playground with FastAPI

![Python](https://img.shields.io/badge/python-v3.13+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-v0.116.1-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Tests](https://img.shields.io/badge/tests-56%20passing-brightgreen.svg)
![Security](https://img.shields.io/badge/security-JWT%20%2B%20OAuth2-orange.svg)
![Status](https://img.shields.io/badge/status-production%20ready-success.svg)
![Educational](https://img.shields.io/badge/purpose-educational-purple.svg)
![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen.svg)

An educational FastAPI project that demonstrates OAuth2 JWT authentication with scope-based authorization. This playground allows users to log in, select custom scopes, generate access tokens, and test those tokens against protected endpoints.

## 🎯 Project Goals

- **Learn OAuth2 Flow**: Understand how JWT tokens are generated and validated
- **Scope-Based Authorization**: Experience how different scopes control access to resources
- **Interactive Testing**: Test token authentication through a user-friendly web interface
- **Real-World Simulation**: Mimic production-like authentication patterns in a safe environment

## 🚀 Features

- **User Authentication**: Login with username/password to receive JWT tokens
- **Custom Scopes**: Select from available scopes (`read:data`, `write:ingest`, `delete:logs`)
- **Token TTL Control**: Configure token expiration time
- **Protected Endpoints**: Test access to three different protected routes
- **Interactive Frontend**: Web-based playground for token generation and testing
- **Comprehensive Testing**: Full test suite covering authentication and authorization

## � Documentation

- **[Learning Guide](docs/learning.md)**: Comprehensive OAuth2 and JWT concepts tutorial
- **[API Documentation](docs/api.md)**: Detailed API endpoint documentation
- **[Architecture Guide](docs/architecture.md)**: System design and implementation details
- **[Usage Examples](docs/usage.md)**: Step-by-step usage instructions

## �🛠️ Technologies Used

- **FastAPI**: Modern, fast web framework for building APIs
- **Python-Jose**: JWT token creation and validation
- **Jinja2**: Template engine for serving HTML
- **Pydantic**: Data validation and settings management
- **HTML/CSS/JavaScript**: Interactive frontend interface
- **Pytest**: Testing framework

## 📦 Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd OAuth2-Token-Playground-with-FastAPI
```

2. **Install dependencies using Poetry**
```bash
poetry install
```

Or using pip:
```bash
pip install -r requirements.txt
```

3. **Run the application**
```bash
uvicorn src.token_playground.main:app --reload
```

4. **Open your browser**
Navigate to `http://localhost:8000` to access the playground

## 🚀 Quickstart Example

1. **Start the server**
```bash
uvicorn src.token_playground.main:app --reload --host 0.0.0.0 --port 8000
```

2. **Login with demo credentials**
- Username: `admin` / Password: `secret` (has all scopes)
- Username: `viewer` / Password: `password` (read-only access)
- Username: `writer` / Password: `password` (write access)

3. **Generate a token**
- Select desired scopes (e.g., `read:data`, `write:ingest`)
- Set TTL (default: 15 minutes)
- Click "Get Token"

4. **Test protected endpoints**
- `/read` - requires `read:data` scope
- `/ingest` - requires `write:ingest` scope  
- `/delete` - requires `delete:logs` scope

## 📚 Learning Objectives

After using this playground, you'll understand:

- **JWT Structure**: How tokens contain claims like subject, scopes, and expiration
- **OAuth2 Flows**: The password grant flow for machine-to-machine authentication
- **Scope Authorization**: How fine-grained permissions control API access
- **Token Lifecycle**: Generation, validation, and expiration handling
- **Security Headers**: Using `Authorization: Bearer <token>` for API calls
- **Error Handling**: Different HTTP status codes for authentication failures

## 📁 Project Structure

```
├── src/token_playground/     # Main application code
│   ├── main.py              # FastAPI app setup and routing
│   ├── auth.py              # Authentication logic
│   ├── tokens.py            # JWT creation and validation
│   ├── routes.py            # Protected API endpoints
│   ├── scopes.py            # Scope definitions and validation
│   └── users.py             # Mock user database
├── frontend/                # Web interface
│   ├── index.html          # Main playground page
│   ├── playground.js       # Frontend JavaScript logic
│   └── styles.css          # Styling for the interface
├── tests/                  # Test suite
│   ├── test_auth.py        # Authentication tests
│   ├── test_tokens.py      # Token handling tests
│   └── test_routes.py      # Protected route tests
└── docs/                   # Documentation
    ├── api.md              # API endpoint documentation
    ├── architecture.md     # System architecture overview
    └── usage.md            # Detailed usage instructions
```

## 🔧 API Endpoints

- `POST /token` - Authenticate and receive JWT token
- `GET /read` - Read data (requires `read:data` scope)
- `POST /ingest` - Ingest data (requires `write:ingest` scope)
- `DELETE /delete` - Delete logs (requires `delete:logs` scope)

## 🧪 Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src/token_playground

# Run specific test file
pytest tests/test_auth.py
```

## 📖 Documentation

- [API Documentation](docs/api.md) - Detailed API endpoint reference
- [Architecture Overview](docs/architecture.md) - System design and flow diagrams
- [Usage Guide](docs/usage.md) - Step-by-step usage instructions

## 🤝 Contributing

This is an educational project. Feel free to fork, experiment, and enhance the playground for your learning needs.

## 📄 License

This project is for educational purposes. Feel free to use and modify as needed.

---

**Happy Learning!** 🎓 Explore OAuth2, JWT tokens, and scope-based authorization in a hands-on way.
