"""
Password Reset Token model - stores reset tokens for forgot password flow.
"""
from datetime import datetime, timedelta
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class PasswordResetToken(Base):
    """
    Stores password reset tokens.
    
    Flow:
    1. User requests reset → token created with expiry
    2. User clicks email link with token
    3. Token verified and password updated
    4. Token marked as used
    """
    __tablename__ = "password_reset_tokens"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # The user this reset token belongs to
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # The reset token (random string)
    token = Column(String(100), unique=True, index=True, nullable=False)
    
    # When the token expires (default: 1 hour from creation)
    expires_at = Column(DateTime, nullable=False)
    
    # Whether the token has been used
    is_used = Column(Boolean, default=False)
    
    # When the token was created
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship back to user
    user = relationship("User", backref="reset_tokens")
    
    def is_valid(self) -> bool:
        """Check if token is still valid (not used and not expired)."""
        return not self.is_used and datetime.utcnow() < self.expires_at
    
    @staticmethod
    def generate_expiry(hours: int = 1) -> datetime:
        """Generate expiry datetime."""
        return datetime.utcnow() + timedelta(hours=hours)
