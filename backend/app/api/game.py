"""
Game API routes - endpoints for playing the cricket card game.
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.game_service import GameService
from app.schemas.game import (
    GameStartResponse, PlayMoveRequest, PlayMoveResponse
)
from app.models.user import User
from app.services.auth_service import get_current_user_optional

router = APIRouter(prefix="/game", tags=["game"])


@router.post("/start", response_model=GameStartResponse)
def start_game(db: Session = Depends(get_db)):
    """
    Start a new game.
    Returns initial player card (with stats) and CPU card (hidden stats).
    """
    service = GameService(db)
    game = service.start_new_game()
    
    if not game:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not start game. Make sure there are at least 2 cricketers in the database."
        )
    
    return game


@router.post("/play", response_model=PlayMoveResponse)
def play_move(request: PlayMoveRequest, db: Session = Depends(get_db)):
    """
    Play a move - select a stat to compare with CPU.
    Returns comparison result and next cards if game continues.
    """
    service = GameService(db)
    result = service.play_move(request)
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found or already ended."
        )
    
    return result


@router.delete("/{game_id}")
def end_game(
    game_id: str, 
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """End a game and get final score."""
    service = GameService(db)
    score = service.end_game(game_id, current_user)
    
    if score is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found."
        )
    
    return {"message": "Game ended", "final_score": score}


@router.get("/{game_id}/state")
def get_game_state(game_id: str, db: Session = Depends(get_db)):
    """Get current game state (for reconnection support)."""
    service = GameService(db)
    state = service.get_game_state(game_id)
    
    if not state:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found."
        )
    
    return state
