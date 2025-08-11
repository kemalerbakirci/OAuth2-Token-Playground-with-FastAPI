"""OAuth2 Token Playground - Main FastAPI application."""

from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.security import OAuth2PasswordRequestForm

from .auth import login_for_access_token, login_with_custom_ttl, TokenRequest
from .routes import router as protected_routes
from .scopes import get_available_scopes
from .users import get_all_users

# Create FastAPI app instance
app = FastAPI(
    title="OAuth2 Token Playground",
    description="Educational FastAPI project demonstrating OAuth2 JWT authentication with scope-based authorization",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (CSS, JS, etc.)
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Set up Jinja2 templates
templates = Jinja2Templates(directory="frontend")

# Include protected routes
app.include_router(protected_routes, tags=["Protected Endpoints"])

@app.get("/", response_class=HTMLResponse)
async def homepage(request: Request):
    """
    Serve the main playground HTML page.
    
    Returns:
        HTMLResponse: The main playground interface
    """
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/token")
async def login_standard(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Standard OAuth2 token endpoint.
    
    Accepts OAuth2PasswordRequestForm with username, password, and scopes.
    """
    return await login_for_access_token(form_data)

@app.post("/token/custom")
async def login_custom(token_request: TokenRequest):
    """
    Custom token endpoint with TTL control.
    
    Accepts JSON with username, password, scopes array, and ttl_minutes.
    """
    return await login_with_custom_ttl(token_request)

@app.get("/info/scopes")
async def get_scopes_info():
    """
    Get information about available scopes.
    
    Returns:
        Dict: Available scopes with descriptions
    """
    return {
        "available_scopes": get_available_scopes(),
        "total_scopes": len(get_available_scopes())
    }

@app.get("/info/users")
async def get_users_info():
    """
    Get information about demo users (for educational purposes).
    
    Returns:
        Dict: Demo users with their allowed scopes
    """
    return {
        "demo_users": get_all_users(),
        "note": "These are demo accounts for educational purposes only"
    }

@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        Dict: Application health status
    """
    return {
        "status": "healthy",
        "service": "OAuth2 Token Playground",
        "version": "0.1.0"
    }

# Add CORS middleware for frontend development
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
