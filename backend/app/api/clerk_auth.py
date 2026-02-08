"""
Clerk Auth API endpoints - handles Clerk OAuth authentication.

Endpoints:
    POST /api/v1/auth/clerk  - Authenticate with Clerk token
"""
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.clerk import verify_clerk_token, get_display_name, ClerkUser
from app.models.user import User
from app.schemas.user import UserResponse, TokenWithUser
from app.core.security import create_access_token


# Create router
router = APIRouter(prefix="/auth", tags=["Clerk Authentication"])


@router.post(
    "/clerk",
    response_model=TokenWithUser,
    summary="Authenticate with Clerk",
    description="Exchange Clerk session token for app JWT and sync user to database."
)
async def clerk_auth(
    authorization: str = Header(..., description="Bearer <clerk_session_token>"),
    db: Session = Depends(get_db)
):
    """
    Authenticate using Clerk.
    
    This endpoint:
    1. Verifies the Clerk session token
    2. Creates or updates the user in our database
    3. Returns our own JWT for API calls
    
    **Request headers:**
    ```
    Authorization: Bearer <clerk_session_token>
    ```
    
    **Returns:**
    - JWT access token for our API
    - User profile data
    """
    # Extract token from header
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format. Use 'Bearer <token>'"
        )
    
    token = authorization.replace("Bearer ", "")
    
    # Verify with Clerk
    clerk_user = await verify_clerk_token(token)
    
    if not clerk_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired Clerk token"
        )
    
    # Find or create user in our database
    user = db.query(User).filter(User.clerk_id == clerk_user.clerk_id).first()
    
    if not user:
        # Check if user exists by email (link existing account)
        if clerk_user.email:
            user = db.query(User).filter(User.email == clerk_user.email).first()
            
            if user:
                # Link existing account to Clerk
                user.clerk_id = clerk_user.clerk_id
                user.auth_provider = 'clerk'
                if clerk_user.image_url:
                    user.avatar_url = clerk_user.image_url
                db.commit()
                db.refresh(user)
    
    if not user:
        # Create new user
        if not clerk_user.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is required for registration"
            )
        
        user = User(
            clerk_id=clerk_user.clerk_id,
            email=clerk_user.email,
            auth_provider='clerk',
            display_name=get_display_name(clerk_user),
            avatar_url=clerk_user.image_url,
            password_hash=None  # No password for Clerk users
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    # Create our JWT token
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id}
    )
    
    return TokenWithUser(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )


@router.get(
    "/clerk/me",
    response_model=UserResponse,
    summary="Get current Clerk user",
    description="Get profile of user authenticated via Clerk token."
)
async def get_clerk_user(
    authorization: str = Header(...),
    db: Session = Depends(get_db)
):
    """
    Get current user profile using Clerk token.
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header"
        )
    
    token = authorization.replace("Bearer ", "")
    
    clerk_user = await verify_clerk_token(token)
    
    if not clerk_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired Clerk token"
        )
    
    user = db.query(User).filter(User.clerk_id == clerk_user.clerk_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found. Please authenticate first."
        )
    
    return UserResponse.model_validate(user)
