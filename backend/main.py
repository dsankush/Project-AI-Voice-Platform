"""
VoiceAI Calling Platform - Main Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import traceback
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import routers
from api.auth import router as auth_router
from api.agents import router as agents_router
from api.calls import router as calls_router  # ← Changed from api.call to api.calls
from api.providers import router as providers_router

# Import analytics and cost routers if they exist
try:
    from api.analytics import router as analytics_router
    HAS_ANALYTICS = True
except ImportError:
    HAS_ANALYTICS = False
    logger.warning("Analytics router not found")

try:
    from api.cost import router as cost_router
    HAS_COST = True
except ImportError:
    HAS_COST = False
    logger.warning("Cost router not found")

# Database setup
from utils.database import engine, Base

# Create database tables
try:
    Base.metadata.create_all(bind=engine)
    logger.info("✅ Database tables created successfully")
except Exception as e:
    logger.error(f"❌ Error creating database tables: {e}")

# ============================================================================
# CREATE APP
# ============================================================================
app = FastAPI(
    title="VoiceAI Calling Platform API",
    version="1.0.0",
    description="AI-powered voice calling platform with OmniDimension integration",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ============================================================================
# CORS Configuration - MUST BE BEFORE ROUTES!
# ============================================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# ============================================================================
# Global Exception Handler
# ============================================================================
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for better error responses"""
    logger.error(f"Global exception: {exc}")
    traceback.print_exc()
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": str(exc),
            "type": type(exc).__name__
        }
    )

# ============================================================================
# Startup & Shutdown Events
# ============================================================================
@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    logger.info("🚀 VoiceAI Calling Platform API starting up...")
    logger.info("📡 CORS enabled for: http://localhost:3000")
    logger.info("✅ Application ready!")

@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    logger.info("👋 VoiceAI Calling Platform API shutting down...")

# ============================================================================
# Root & Health Check Endpoints
# ============================================================================
@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "message": "VoiceAI Calling Platform API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "VoiceAI API",
        "version": "1.0.0"
    }

# ============================================================================
# Include API Routers
# ============================================================================
app.include_router(auth_router, tags=["Authentication"])
app.include_router(agents_router, tags=["Agents"])
app.include_router(calls_router, tags=["Calls"])
app.include_router(providers_router, tags=["Providers"])

# Include optional routers
if HAS_ANALYTICS:
    app.include_router(analytics_router, tags=["Analytics"])
    logger.info("✅ Analytics router included")

if HAS_COST:
    app.include_router(cost_router, tags=["Cost"])
    logger.info("✅ Cost router included")

# ============================================================================
# Log all registered routes
# ============================================================================
@app.on_event("startup")
async def log_routes():
    """Log all registered routes on startup"""
    logger.info("📋 Registered routes:")
    for route in app.routes:
        if hasattr(route, "methods"):
            logger.info(f"  {route.methods} {route.path}")