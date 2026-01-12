"""
Leaderboard API routes - endpoints for viewing top scores.
"""
from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse

router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])


@router.get("/", response_model=List[UserResponse])
def get_leaderboard(
    limit: int = Query(default=10, ge=1, le=100, description="Number of top players to return"),
    db: Session = Depends(get_db)
):
    """
    Get the leaderboard - top players sorted by high score.
    
    Returns a list of users with their scores, sorted by:
    1. high_score (descending)
    2. games_played (descending) - as tiebreaker
    
    Query params:
        limit: Number of players to return (1-100, default 10)
    """
    users = (
        db.query(User)
        .filter(User.is_active == True)
        .filter(User.games_played > 0)  # Only show players who have played
        .order_by(desc(User.high_score), desc(User.games_played))
        .limit(limit)
        .all()
    )
    
    return users


@router.get("/me/rank")
def get_my_rank(
    db: Session = Depends(get_db)
):
    """
    Get the current user's rank on the leaderboard.
    
    Note: This is a placeholder - requires authentication.
    In a full implementation, inject current_user dependency.
    """
    # For now, return a simple response
    # TODO: Add authentication and calculate actual rank
    return {
        "message": "Rank endpoint - requires authentication",
        "hint": "Use GET /leaderboard to see top players"
    }
