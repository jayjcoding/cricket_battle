"""
Multiplayer Game Schemas - Pydantic models for WebSocket messages.
"""
from typing import List, Optional, Literal
from pydantic import BaseModel
from app.schemas.cricketer import CricketerResponse


# =============================================================================
# WEBSOCKET MESSAGE TYPES
# =============================================================================

class WSMessage(BaseModel):
    """Base WebSocket message."""
    type: str
    

class WSError(WSMessage):
    """Error message."""
    type: Literal["error"] = "error"
    message: str


# =============================================================================
# LOBBY MESSAGES
# =============================================================================

class CreateRoomRequest(WSMessage):
    """Request to create a new game room."""
    type: Literal["create_room"] = "create_room"
    player_name: str


class JoinRoomRequest(WSMessage):
    """Request to join an existing room."""
    type: Literal["join_room"] = "join_room"
    room_code: str
    player_name: str


class RoomCreated(WSMessage):
    """Response when room is created."""
    type: Literal["room_created"] = "room_created"
    room_code: str
    player_id: str


class RoomJoined(WSMessage):
    """Response when player joins room."""
    type: Literal["room_joined"] = "room_joined"
    room_code: str
    player_id: str
    opponent_name: str


class OpponentJoined(WSMessage):
    """Notification when opponent joins."""
    type: Literal["opponent_joined"] = "opponent_joined"
    opponent_name: str


class PlayerDisconnected(WSMessage):
    """Notification when opponent disconnects."""
    type: Literal["player_disconnected"] = "player_disconnected"
    message: str


# =============================================================================
# CARD SELECTION PHASE
# =============================================================================

class CardsDealt(WSMessage):
    """Cards dealt to player for selection."""
    type: Literal["cards_dealt"] = "cards_dealt"
    cards: List[CricketerResponse]  # 15 cards to choose from


class SelectCardsRequest(WSMessage):
    """Player selects 11 cards from their 15."""
    type: Literal["select_cards"] = "select_cards"
    selected_card_ids: List[int]  # IDs of 11 selected cards


class CardsSelected(WSMessage):
    """Confirmation that cards were selected."""
    type: Literal["cards_selected"] = "cards_selected"
    message: str


class WaitingForOpponent(WSMessage):
    """Waiting for opponent to select cards."""
    type: Literal["waiting_for_opponent"] = "waiting_for_opponent"
    message: str


class BothPlayersReady(WSMessage):
    """Both players have selected cards, game starting."""
    type: Literal["both_players_ready"] = "both_players_ready"
    message: str


# =============================================================================
# GAME PLAY MESSAGES
# =============================================================================

class RoundStart(WSMessage):
    """New round starting - player receives their card."""
    type: Literal["round_start"] = "round_start"
    round_number: int
    total_rounds: int
    your_card: CricketerResponse
    opponent_card_hidden: dict  # Only name, country, role visible
    your_turn: bool  # True if this player picks the stat
    your_score: int
    opponent_score: int


class SelectStatRequest(WSMessage):
    """Player selects a stat to compare."""
    type: Literal["select_stat"] = "select_stat"
    stat: str  # matches, runs, batting_avg, strike_rate, wickets, economy


class RoundResult(WSMessage):
    """Result of the round."""
    type: Literal["round_result"] = "round_result"
    round_number: int
    selected_stat: str
    your_value: Optional[float]
    opponent_value: Optional[float]
    your_card: CricketerResponse
    opponent_card: CricketerResponse
    winner: Literal["you", "opponent", "draw"]
    your_score: int
    opponent_score: int
    message: str


class GameOver(WSMessage):
    """Game has ended."""
    type: Literal["game_over"] = "game_over"
    winner: Literal["you", "opponent", "draw"]
    your_score: int
    opponent_score: int
    message: str


# =============================================================================
# UTILITY
# =============================================================================

class Ping(WSMessage):
    """Keep-alive ping."""
    type: Literal["ping"] = "ping"


class Pong(WSMessage):
    """Keep-alive pong response."""
    type: Literal["pong"] = "pong"


class ReadyForNextRound(WSMessage):
    """Player is ready for next round."""
    type: Literal["ready_for_next_round"] = "ready_for_next_round"


class WaitingForContinue(WSMessage):
    """Server telling client to wait for opponent."""
    type: Literal["waiting_for_continue"] = "waiting_for_continue"
