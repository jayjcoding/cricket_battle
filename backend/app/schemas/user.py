"""
Pydantic schemas for User - request/response validation.

These schemas define:
1. What data we accept in requests (UserCreate, UserLogin)
2. What data we return in responses (UserResponse, Token)
3. Data validation rules (email format, password length, etc.)
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


# =============================================================================
# REQUEST SCHEMAS (What we accept from the client)
# =============================================================================

class UserCreate(BaseModel):
    """
    Schema for creating a new user (registration).
    
    Client sends:
    {
        "email": "jay@example.com",
        "password": "cricket123",
        "display_name": "Jay"  // optional
    }
    """
    # EmailStr automatically validates email format
    email: EmailStr
    
    # Password must be at least 6 characters
    password: str = Field(..., min_length=6, max_length=100)
    
    # Display name is optional (will default to email prefix)
    display_name: Optional[str] = Field(None, max_length=100)


class UserLogin(BaseModel):
    """
    Schema for logging in.
    
    Client sends:
    {
        "email": "jay@example.com",
        "password": "cricket123"
    }
    """
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    """
    Schema for updating user profile.
    All fields are optional - only update what's provided.
    
    Client sends:
    {
        "display_name": "New Name",
        "avatar_url": "https://..."
    }
    """
    display_name: Optional[str] = Field(None, max_length=100)
    avatar_url: Optional[str] = Field(None, max_length=500)


class PasswordChange(BaseModel):
    """Schema for changing password."""
    current_password: str
    new_password: str = Field(..., min_length=6, max_length=100)


# =============================================================================
# RESPONSE SCHEMAS (What we return to the client)
# =============================================================================

class UserResponse(BaseModel):
    """
    Schema for returning user data.
    
    Note: We NEVER return password_hash!
    
    Server returns:
    {
        "id": 1,
        "email": "jay@example.com",
        "display_name": "Jay",
        "high_score": 42,
        "games_played": 10,
        ...
    }
    """
    id: int
    email: str
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    high_score: int = 0
    games_played: int = 0
    total_wins: int = 0
    is_active: bool = True
    created_at: datetime
    
    class Config:
        # This allows us to create UserResponse directly from SQLAlchemy model
        from_attributes = True


class Token(BaseModel):
    """
    Schema for JWT token response.
    
    Server returns after login/register:
    {
        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "token_type": "bearer"
    }
    """
    access_token: str
    token_type: str = "bearer"


class TokenWithUser(BaseModel):
    """
    Schema for login/register response - includes both token and user data.
    
    Server returns:
    {
        "access_token": "eyJhbG...",
        "token_type": "bearer",
        "user": { id, email, display_name, ... }
    }
    """
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# =============================================================================
# MESSAGE SCHEMAS (For simple responses)
# =============================================================================

class Message(BaseModel):
    """Simple message response."""
    message: str
    success: bool = True


# =============================================================================
# PASSWORD RESET SCHEMAS
# =============================================================================

class PasswordResetRequest(BaseModel):
    """Schema for requesting a password reset email."""
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    """Schema for confirming password reset with token."""
    token: str
    new_password: str = Field(..., min_length=6, max_length=100)

