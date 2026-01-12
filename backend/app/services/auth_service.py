"""
Authentication service - business logic for auth operations.

This service handles:
1. User registration (create account)
2. User login (verify credentials)
3. Getting current user from token
4. Updating user profile
"""
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import (
    verify_password, 
    get_password_hash, 
    create_access_token,
    verify_token,
    TokenData
)
from app.core.database import get_db


# =============================================================================
# OAUTH2 SETUP
# =============================================================================

# OAuth2PasswordBearer tells FastAPI how to get the token from requests
# tokenUrl is the endpoint where clients get tokens (for Swagger UI)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

# Optional version - doesn't require auth (for endpoints that work with/without login)
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


# =============================================================================
# AUTH SERVICE CLASS
# =============================================================================

class AuthService:
    """
    Service class for authentication operations.
    
    Usage:
        auth_service = AuthService(db)
        user = auth_service.register(user_data)
        token = auth_service.login(email, password)
    """
    
    def __init__(self, db: Session):
        """Initialize with database session."""
        self.db = db
    
    # -------------------------------------------------------------------------
    # USER LOOKUP
    # -------------------------------------------------------------------------
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Find a user by their email address.
        
        Args:
            email: Email to search for
            
        Returns:
            User object if found, None otherwise
        """
        return self.db.query(User).filter(User.email == email.lower()).first()
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        Find a user by their ID.
        
        Args:
            user_id: User ID to search for
            
        Returns:
            User object if found, None otherwise
        """
        return self.db.query(User).filter(User.id == user_id).first()
    
    # -------------------------------------------------------------------------
    # REGISTRATION
    # -------------------------------------------------------------------------
    
    def register(self, user_data: UserCreate) -> User:
        """
        Register a new user.
        
        Steps:
        1. Check if email already exists → error if yes
        2. Hash the password
        3. Create user with default display_name if not provided
        4. Save to database
        5. Return the new user
        
        Args:
            user_data: UserCreate schema with email, password, optional display_name
            
        Returns:
            The newly created User object
            
        Raises:
            HTTPException 400: If email already registered
        """
        # Step 1: Check if email exists
        existing_user = self.get_user_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Step 2: Hash the password
        password_hash = get_password_hash(user_data.password)
        
        # Step 3: Create display_name if not provided
        # Use part before @ in email as default
        display_name = user_data.display_name
        if not display_name:
            display_name = user_data.email.split("@")[0]
        
        # Step 4: Create user object
        new_user = User(
            email=user_data.email.lower(),  # Store emails in lowercase
            password_hash=password_hash,
            display_name=display_name
        )
        
        # Step 5: Save to database
        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)  # Get the auto-generated ID
        
        return new_user
    
    # -------------------------------------------------------------------------
    # LOGIN
    # -------------------------------------------------------------------------
    
    def authenticate(self, email: str, password: str) -> Optional[User]:
        """
        Authenticate a user with email and password.
        
        Steps:
        1. Find user by email
        2. Verify password hash
        3. Return user if valid, None otherwise
        
        Args:
            email: User's email
            password: Plain text password to verify
            
        Returns:
            User object if credentials valid, None otherwise
        """
        # Step 1: Find user
        user = self.get_user_by_email(email)
        if not user:
            return None
        
        # Step 2: Verify password
        if not verify_password(password, user.password_hash):
            return None
        
        # Step 3: Check if account is active
        if not user.is_active:
            return None
        
        return user
    
    def create_token_for_user(self, user: User) -> str:
        """
        Create a JWT token for a user.
        
        Args:
            user: User object to create token for
            
        Returns:
            JWT token string
        """
        # "sub" (subject) is a standard JWT claim for the user identifier
        token_data = {
            "sub": user.email,
            "user_id": user.id
        }
        return create_access_token(token_data)
    
    # -------------------------------------------------------------------------
    # PROFILE UPDATES
    # -------------------------------------------------------------------------
    
    def update_user(self, user: User, update_data: UserUpdate) -> User:
        """
        Update user profile.
        
        Args:
            user: User to update
            update_data: Fields to update
            
        Returns:
            Updated user object
        """
        # Only update fields that were provided
        if update_data.display_name is not None:
            user.display_name = update_data.display_name
        if update_data.avatar_url is not None:
            user.avatar_url = update_data.avatar_url
        
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def update_game_stats(self, user: User, score: int, won_rounds: int) -> User:
        """
        Update user's game statistics after a game ends.
        
        Args:
            user: User who played
            score: Final score of the game
            won_rounds: Number of rounds won in this game
            
        Returns:
            Updated user object
        """
        user.games_played += 1
        user.total_wins += won_rounds
        
        # Update high score if this is a new record
        if score > user.high_score:
            user.high_score = score
        
        self.db.commit()
        self.db.refresh(user)
        return user
    
    # -------------------------------------------------------------------------
    # PASSWORD RESET
    # -------------------------------------------------------------------------
    
    def create_password_reset_token(self, email: str) -> Optional[str]:
        """
        Create a password reset token for a user.
        
        Args:
            email: User's email address
            
        Returns:
            Reset token string if user exists, None otherwise
            
        Note:
            We don't reveal if email exists for security (prevent enumeration).
            The API should always return success message.
        """
        import secrets
        from app.models.password_reset import PasswordResetToken
        
        user = self.get_user_by_email(email)
        if not user:
            return None
        
        # Generate a secure random token
        token = secrets.token_urlsafe(32)
        
        # Create reset token record
        reset_token = PasswordResetToken(
            user_id=user.id,
            token=token,
            expires_at=PasswordResetToken.generate_expiry(hours=1)
        )
        
        self.db.add(reset_token)
        self.db.commit()
        
        return token
    
    def reset_password(self, token: str, new_password: str) -> bool:
        """
        Reset a user's password using a reset token.
        
        Args:
            token: The reset token from email link
            new_password: The new password to set
            
        Returns:
            True if password was reset, False if token is invalid
        """
        from app.models.password_reset import PasswordResetToken
        
        # Find the token
        reset_token = (
            self.db.query(PasswordResetToken)
            .filter(PasswordResetToken.token == token)
            .first()
        )
        
        if not reset_token or not reset_token.is_valid():
            return False
        
        # Get the user
        user = self.get_user_by_id(reset_token.user_id)
        if not user:
            return False
        
        # Update password
        user.password_hash = get_password_hash(new_password)
        
        # Mark token as used
        reset_token.is_used = True
        
        self.db.commit()
        return True


# =============================================================================
# DEPENDENCY FUNCTIONS (Used in route handlers)
# =============================================================================

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency that gets the current logged-in user from JWT token.
    
    Usage in route:
        @app.get("/me")
        def get_profile(current_user: User = Depends(get_current_user)):
            return current_user
    
    How it works:
    1. FastAPI automatically extracts token from "Authorization: Bearer <token>" header
    2. We verify the token and get user_id
    3. We fetch the user from database
    4. If anything fails, return 401 Unauthorized
    """
    # Define the error we'll raise if auth fails
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # Verify the token
    token_data = verify_token(token)
    if token_data is None:
        raise credentials_exception
    
    # Get user from database
    auth_service = AuthService(db)
    user = auth_service.get_user_by_id(token_data.user_id)
    
    if user is None:
        raise credentials_exception
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled"
        )
    
    return user


async def get_current_user_optional(
    token: Optional[str] = Depends(oauth2_scheme_optional),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """
    Same as get_current_user, but returns None instead of raising error.
    
    Useful for endpoints that work for both guests and logged-in users.
    
    Usage:
        @app.get("/game/start")
        def start_game(current_user: Optional[User] = Depends(get_current_user_optional)):
            if current_user:
                # Logged in user - save stats
            else:
                # Guest - don't save stats
    """
    if token is None:
        return None
    
    token_data = verify_token(token)
    if token_data is None:
        return None
    
    auth_service = AuthService(db)
    user = auth_service.get_user_by_id(token_data.user_id)
    
    return user if user and user.is_active else None
