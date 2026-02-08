"""
User model - represents a user account in the database.

This is the SQLAlchemy model that defines the 'users' table.
Each row in this table is one user account.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from app.core.database import Base


class User(Base):
    """
    User account model.
    
    Table columns:
    - id: Unique identifier (auto-generated)
    - clerk_id: Clerk user ID (for OAuth users)
    - email: Login email (must be unique)
    - password_hash: Bcrypt hash of password (nullable for OAuth users)
    - display_name: Name shown on leaderboard
    - avatar_url: Profile picture URL (optional)
    - high_score: Best game score ever
    - games_played: Total number of games played
    - is_active: Can be set to False to disable account
    - created_at: When account was created
    - updated_at: When account was last modified
    """
    __tablename__ = "users"
    
    # Primary key - auto-incrementing ID
    id = Column(Integer, primary_key=True, index=True)
    
    # Clerk ID - for OAuth/Clerk authentication
    # This is the unique identifier from Clerk
    clerk_id = Column(String(255), unique=True, index=True, nullable=True)
    
    # Auth provider - 'local' for password auth, 'clerk' for Clerk OAuth
    auth_provider = Column(String(50), default='local')
    
    # Email - used for login, must be unique
    # index=True makes lookups by email faster
    email = Column(String(255), unique=True, index=True, nullable=False)
    
    # Password hash - NEVER store plain passwords!
    # Nullable for Clerk/OAuth users who don't have passwords
    password_hash = Column(String(255), nullable=True)
    
    # Display name - shown on leaderboard
    # Defaults to email prefix if not provided
    display_name = Column(String(100), nullable=True)
    
    # Avatar URL - profile picture (optional)
    avatar_url = Column(String(500), nullable=True)
    
    # Game statistics
    high_score = Column(Integer, default=0)
    games_played = Column(Integer, default=0)
    total_wins = Column(Integer, default=0)  # Total round wins across all games
    
    # Account status
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}', clerk_id='{self.clerk_id}')>"
