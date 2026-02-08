"""
Analytics API endpoints - game statistics and reporting.

Endpoints:
    GET /api/v1/analytics/daily     - Games played per day
    GET /api/v1/analytics/summary   - Overall statistics
    POST /api/v1/analytics/log      - Log a game session
"""
from datetime import datetime, date, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional, List
from pydantic import BaseModel

from app.core.database import get_db
from app.models.game_session import GameSession
from app.models.user import User


# Pydantic models
class GameSessionCreate(BaseModel):
    """Request body to log a game session."""
    game_mode: str = "single"
    outcome: Optional[str] = None  # 'win', 'loss', 'draw'
    player_score: int = 0
    opponent_score: int = 0
    rounds_played: int = 0
    duration_seconds: Optional[int] = None
    
    # Security: Input validation
    @property
    def is_valid(self) -> bool:
        """Validate inputs to prevent abuse."""
        # Game mode must be known
        if self.game_mode not in ['single', 'multiplayer']:
            return False
        # Outcome must be valid if provided
        if self.outcome and self.outcome not in ['win', 'loss', 'draw']:
            return False
        # Scores must be reasonable (0-100)
        if not (0 <= self.player_score <= 100):
            return False
        if not (0 <= self.opponent_score <= 100):
            return False
        # Rounds must be reasonable (1-50)
        if not (0 <= self.rounds_played <= 50):
            return False
        # Duration must be reasonable (0-3600 seconds = 1 hour max)
        if self.duration_seconds and not (0 <= self.duration_seconds <= 3600):
            return False
        return True


class GameSessionResponse(BaseModel):
    """Response for a logged game session."""
    id: int
    game_mode: str
    outcome: Optional[str]
    player_score: int
    opponent_score: int
    started_at: datetime
    
    class Config:
        from_attributes = True


class DailyStats(BaseModel):
    """Games played on a specific day."""
    date: str
    total_games: int
    single_player: int
    multiplayer: int
    wins: int
    losses: int


class AnalyticsSummary(BaseModel):
    """Overall analytics summary."""
    total_games_all_time: int
    total_games_today: int
    total_games_this_week: int
    single_player_games: int
    multiplayer_games: int
    unique_players: int
    daily_breakdown: List[DailyStats]


# Create router
router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.post(
    "/log",
    response_model=GameSessionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Log a game session",
    description="Record a completed game for analytics tracking."
)
def log_game_session(
    session_data: GameSessionCreate,
    user_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """
    Log a completed game session.
    
    Called by the game when a match ends.
    User ID is optional (guests can play too).
    """
    # Security: Validate input
    if not session_data.is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid game session data"
        )
    
    now = datetime.utcnow()
    
    game_session = GameSession(
        user_id=user_id,
        game_mode=session_data.game_mode,
        outcome=session_data.outcome,
        player_score=session_data.player_score,
        opponent_score=session_data.opponent_score,
        rounds_played=session_data.rounds_played,
        duration_seconds=session_data.duration_seconds,
        started_at=now,
        ended_at=now,
        game_date=now.strftime("%Y-%m-%d")
    )
    
    db.add(game_session)
    db.commit()
    db.refresh(game_session)
    
    return game_session


@router.get(
    "/daily",
    response_model=List[DailyStats],
    summary="Get daily game statistics",
    description="Get games played per day for the last N days."
)
def get_daily_stats(
    days: int = Query(default=7, ge=1, le=90, description="Number of days to look back"),
    db: Session = Depends(get_db)
):
    """
    Get games played per day.
    
    Returns breakdown of:
    - Total games
    - Single player vs multiplayer
    - Win/loss counts
    """
    results = []
    today = date.today()
    
    for i in range(days):
        target_date = today - timedelta(days=i)
        date_str = target_date.strftime("%Y-%m-%d")
        
        # Query stats for this day
        day_query = db.query(GameSession).filter(GameSession.game_date == date_str)
        
        total = day_query.count()
        single = day_query.filter(GameSession.game_mode == "single").count()
        multi = day_query.filter(GameSession.game_mode == "multiplayer").count()
        wins = day_query.filter(GameSession.outcome == "win").count()
        losses = day_query.filter(GameSession.outcome == "loss").count()
        
        results.append(DailyStats(
            date=date_str,
            total_games=total,
            single_player=single,
            multiplayer=multi,
            wins=wins,
            losses=losses
        ))
    
    return results


@router.get(
    "/summary",
    response_model=AnalyticsSummary,
    summary="Get analytics summary",
    description="Get overall game statistics and daily breakdown."
)
def get_analytics_summary(
    db: Session = Depends(get_db)
):
    """
    Get overall analytics summary.
    
    Includes:
    - Total games all time
    - Games today and this week
    - Breakdown by game mode
    - Unique player count
    - Last 7 days breakdown
    """
    today = date.today()
    week_ago = today - timedelta(days=7)
    today_str = today.strftime("%Y-%m-%d")
    
    # Total games
    total_all_time = db.query(GameSession).count()
    
    # Games today
    total_today = db.query(GameSession).filter(
        GameSession.game_date == today_str
    ).count()
    
    # Games this week
    total_week = db.query(GameSession).filter(
        GameSession.started_at >= week_ago
    ).count()
    
    # By game mode
    single_player = db.query(GameSession).filter(
        GameSession.game_mode == "single"
    ).count()
    
    multiplayer = db.query(GameSession).filter(
        GameSession.game_mode == "multiplayer"
    ).count()
    
    # Unique players
    unique_players = db.query(func.count(func.distinct(GameSession.user_id))).filter(
        GameSession.user_id.isnot(None)
    ).scalar() or 0
    
    # Daily breakdown (last 7 days)
    daily = get_daily_stats(days=7, db=db)
    
    return AnalyticsSummary(
        total_games_all_time=total_all_time,
        total_games_today=total_today,
        total_games_this_week=total_week,
        single_player_games=single_player,
        multiplayer_games=multiplayer,
        unique_players=unique_players,
        daily_breakdown=daily
    )
