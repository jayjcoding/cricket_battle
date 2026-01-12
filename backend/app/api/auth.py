"""
Auth API endpoints - handles registration, login, and profile management.

Endpoints:
    POST /api/v1/auth/register  - Create new account
    POST /api/v1/auth/login     - Login and get token
    GET  /api/v1/auth/me        - Get current user profile
    PUT  /api/v1/auth/me        - Update current user profile
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from app.schemas.user import (
    UserCreate, 
    UserLogin, 
    UserResponse, 
    UserUpdate,
    Token,
    TokenWithUser,
    Message
)
from app.services.auth_service import AuthService, get_current_user


# Create router with prefix and tags (for Swagger UI organization)
router = APIRouter(prefix="/auth", tags=["Authentication"])


# =============================================================================
# REGISTRATION
# =============================================================================

@router.post(
    "/register", 
    response_model=TokenWithUser,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account with email and password."
)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """
    Register a new user.
    
    **Request body:**
    ```json
    {
        "email": "jay@example.com",
        "password": "cricket123",
        "display_name": "Jay"  // optional
    }
    ```
    
    **Returns:**
    - JWT access token
    - User profile data
    
    **Errors:**
    - 400: Email already registered
    """
    # Create auth service instance
    auth_service = AuthService(db)
    
    # Register the user (raises HTTPException if email exists)
    user = auth_service.register(user_data)
    
    # Create JWT token for the new user
    access_token = auth_service.create_token_for_user(user)
    
    # Return token and user data
    return TokenWithUser(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )


# =============================================================================
# LOGIN
# =============================================================================

@router.post(
    "/login",
    response_model=TokenWithUser,
    summary="Login to get access token",
    description="Authenticate with email and password to receive JWT token."
)
def login(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    """
    Login with email and password.
    
    **Request body:**
    ```json
    {
        "email": "jay@example.com",
        "password": "cricket123"
    }
    ```
    
    **Returns:**
    - JWT access token (valid for 7 days)
    - User profile data
    
    **Errors:**
    - 401: Invalid email or password
    """
    auth_service = AuthService(db)
    
    # Authenticate user
    user = auth_service.authenticate(user_data.email, user_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create token
    access_token = auth_service.create_token_for_user(user)
    
    return TokenWithUser(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )


# OAuth2 compatible login endpoint (for Swagger UI "Authorize" button)
@router.post(
    "/token",
    response_model=Token,
    include_in_schema=False  # Hide from docs (it's for Swagger UI only)
)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    OAuth2 compatible login endpoint.
    
    This is used by FastAPI's Swagger UI "Authorize" button.
    It expects form data instead of JSON.
    """
    auth_service = AuthService(db)
    
    user = auth_service.authenticate(form_data.username, form_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = auth_service.create_token_for_user(user)
    
    return Token(access_token=access_token, token_type="bearer")


# =============================================================================
# CURRENT USER PROFILE
# =============================================================================

@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user profile",
    description="Get the profile of the currently logged-in user."
)
def get_current_user_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Get current user's profile.
    
    **Requires authentication** (Bearer token in header)
    
    **Returns:**
    - User profile data including game stats
    """
    return UserResponse.model_validate(current_user)


@router.put(
    "/me",
    response_model=UserResponse,
    summary="Update current user profile",
    description="Update the profile of the currently logged-in user."
)
def update_current_user_profile(
    update_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update current user's profile.
    
    **Requires authentication**
    
    **Request body (all fields optional):**
    ```json
    {
        "display_name": "New Name",
        "avatar_url": "https://example.com/avatar.jpg"
    }
    ```
    
    **Returns:**
    - Updated user profile
    """
    auth_service = AuthService(db)
    updated_user = auth_service.update_user(current_user, update_data)
    return UserResponse.model_validate(updated_user)


# =============================================================================
# UTILITY ENDPOINTS
# =============================================================================

@router.get(
    "/verify",
    response_model=Message,
    summary="Verify token is valid",
    description="Check if the current token is still valid."
)
def verify_token_endpoint(
    current_user: User = Depends(get_current_user)
):
    """
    Verify that the current token is valid.
    
    **Requires authentication**
    
    Useful for frontend to check if stored token is still valid.
    """
    return Message(
        message=f"Token is valid for user: {current_user.email}",
        success=True
    )


# =============================================================================
# PASSWORD RESET
# =============================================================================

@router.post(
    "/forgot-password",
    response_model=Message,
    summary="Request password reset",
    description="Send a password reset link to the user's email."
)
def forgot_password(
    email_data: "PasswordResetRequest",
    db: Session = Depends(get_db)
):
    """
    Request a password reset.
    
    **Request body:**
    ```json
    {
        "email": "jay@example.com"
    }
    ```
    
    **Returns:**
    - Success message (always, to prevent email enumeration)
    
    **Note:**
    For security, we always return success even if email doesn't exist.
    In production, this would send an email with a reset link.
    """
    from app.schemas.user import PasswordResetRequest
    
    auth_service = AuthService(db)
    
    # Create reset token (returns None if user doesn't exist)
    token = auth_service.create_password_reset_token(email_data.email)
    
    if token:
        # In production, send email here:
        # send_reset_email(email_data.email, token)
        
        # For development, log the token (remove in production!)
        print(f"🔐 Password reset token for {email_data.email}: {token}")
        print(f"   Reset URL: http://localhost:5173/reset-password?token={token}")
    
    # Always return success (security: don't reveal if email exists)
    return Message(
        message="If an account exists with this email, a reset link has been sent.",
        success=True
    )


@router.post(
    "/reset-password",
    response_model=Message,
    summary="Reset password with token",
    description="Reset password using the token from email link."
)
def reset_password(
    reset_data: "PasswordResetConfirm",
    db: Session = Depends(get_db)
):
    """
    Reset password using a reset token.
    
    **Request body:**
    ```json
    {
        "token": "abc123...",
        "new_password": "newpassword123"
    }
    ```
    
    **Returns:**
    - Success or error message
    
    **Errors:**
    - 400: Invalid or expired token
    """
    from app.schemas.user import PasswordResetConfirm
    
    auth_service = AuthService(db)
    
    success = auth_service.reset_password(reset_data.token, reset_data.new_password)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )
    
    return Message(
        message="Password has been reset successfully. You can now login with your new password.",
        success=True
    )


# Import for type hints (at module level to avoid issues)
from app.schemas.user import PasswordResetRequest, PasswordResetConfirm

