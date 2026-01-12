"""
FastAPI application entry point.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_db
from app.api.router import api_router
from app.seed_data import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.
    Initializes database and seeds data on startup.
    """
    # Startup
    print("🏏 Starting Cricket Cards Game API...")
    init_db()
    seed_database()
    print("✅ Database initialized and seeded!")
    
    yield
    
    # Shutdown
    print("👋 Shutting down Cricket Cards Game API...")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A cricket card comparison game API",
    lifespan=lifespan,
)

# CORS middleware - configured for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get("/")
def root():
    """Root endpoint - API health check."""
    return {
        "message": "🏏 Cricket Cards Game API",
        "version": settings.app_version,
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
