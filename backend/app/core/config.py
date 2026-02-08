"""
Application configuration using Pydantic Settings.
Easily extendable for different environments.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # App settings
    app_name: str = "Cricket Cards Game"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # API settings
    api_v1_prefix: str = "/api/v1"
    
    # Database settings
    database_url: str = "sqlite:///./cricket_cards.db"
    
    # CORS settings
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Security settings
    secret_key: str = "your-super-secret-key-change-in-production"
    access_token_expire_minutes: int = 10080
        
    # Future: WebSocket settings
    websocket_enabled: bool = False
    
    # Future: Redis for session/cache
    redis_url: Optional[str] = None
    
    # Clerk authentication
    clerk_publishable_key: Optional[str] = None
    clerk_secret_key: Optional[str] = None
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
