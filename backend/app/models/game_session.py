"""
GameSession model - tracks individual game sessions for analytics.

This table logs each game played, allowing analytics like:
- Games played per day
- Win/loss rates
- Popular game modes
- Average game duration
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Boolean
from app.core.database import Base


class GameSession(Base):
    """
    Individual game session record for analytics.
    
    Each row represents one game played by a user.
    """
    __tablename__ = "game_sessions"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # User who played (nullable for guest users)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    
    # Game mode: 'single' for vs CPU, 'multiplayer' for PvP
    game_mode = Column(String(50), default='single', index=True)
    
    # Game outcome for the user: 'win', 'loss', 'draw'
    outcome = Column(String(20), nullable=True)
    
    # Score details
    player_score = Column(Integer, default=0)
    opponent_score = Column(Integer, default=0)
    
    # Rounds played in this game
    rounds_played = Column(Integer, default=0)
    
    # Duration in seconds (if tracked)
    duration_seconds = Column(Integer, nullable=True)
    
    # Timestamps
    started_at = Column(DateTime, default=datetime.utcnow, index=True)
    ended_at = Column(DateTime, nullable=True)
    
    # Date only for easier daily aggregation
    game_date = Column(String(10), index=True)  # Format: YYYY-MM-DD
    
    def __repr__(self):
        return f"<GameSession(id={self.id}, user_id={self.user_id}, mode={self.game_mode}, outcome={self.outcome})>"
