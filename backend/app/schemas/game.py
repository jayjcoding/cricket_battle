"""
Pydantic schemas for Game logic.
Updated for IPL stats.
"""
from pydantic import BaseModel, Field
from typing import Optional, Literal
from app.schemas.cricketer import CricketerResponse, CricketerCard


# Available stats for comparison (IPL stats)
StatType = Literal["matches", "runs", "batting_avg", "strike_rate", "wickets", "economy"]


class GameState(BaseModel):
    """Current state of the game."""
    game_id: str
    score: int = 0
    player_card: CricketerResponse  # Player can see their full card
    cpu_card_hidden: CricketerCard  # CPU card shown without stats
    is_game_over: bool = False
    last_result: Optional[str] = None  # "win", "lose", "draw"
    

class GameStartResponse(BaseModel):
    """Response when starting a new game."""
    game_id: str
    message: str
    player_card: CricketerResponse
    cpu_card_hidden: CricketerCard
    available_stats: list[str] = [
        "matches", "runs", "batting_avg", "strike_rate", "wickets", "economy"
    ]


class PlayMoveRequest(BaseModel):
    """Request to play a move - select a stat to compare."""
    game_id: str
    selected_stat: StatType


class PlayMoveResponse(BaseModel):
    """Response after playing a move."""
    player_card: CricketerResponse
    cpu_card: CricketerResponse  # Now revealed with full stats
    selected_stat: str
    player_value: Optional[float]  # Can be None for economy (never bowled)
    cpu_value: Optional[float]
    result: Literal["win", "lose", "draw"]
    new_score: int
    is_game_over: bool
    message: str
    # If game continues, next cards are provided
    next_player_card: Optional[CricketerResponse] = None
    next_cpu_card_hidden: Optional[CricketerCard] = None


class GameOverResponse(BaseModel):
    """Response when game ends."""
    final_score: int
    message: str
    is_high_score: bool = False
