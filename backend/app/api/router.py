"""
Main API router - aggregates all route modules.
"""
from fastapi import APIRouter

from app.api import auth, cricketers, game, leaderboard, websocket

api_router = APIRouter()

# Include all route modules
api_router.include_router(auth.router)         # Auth endpoints (/auth/register, /auth/login, etc.)
api_router.include_router(cricketers.router)   # Cricketers CRUD
api_router.include_router(game.router)         # Game logic
api_router.include_router(leaderboard.router)  # Leaderboard
api_router.include_router(websocket.router)    # WebSocket for multiplayer

