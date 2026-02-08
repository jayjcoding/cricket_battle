"""
Multiplayer Game Service - Manages game rooms and WebSocket connections.

This handles:
1. Room creation and joining
2. Card dealing and selection
3. Turn-based gameplay
4. Score tracking
"""
import random
import string
from typing import Dict, List, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
from fastapi import WebSocket

from app.schemas.cricketer import CricketerResponse


class GamePhase(Enum):
    """Current phase of the multiplayer game."""
    WAITING_FOR_OPPONENT = "waiting_for_opponent"
    SELECTING_CARDS = "selecting_cards"
    PLAYING = "playing"
    FINISHED = "finished"


@dataclass
class Player:
    """Represents a player in a multiplayer game."""
    player_id: str
    name: str
    websocket: WebSocket
    dealt_cards: List[CricketerResponse] = field(default_factory=list)  # 15 cards
    selected_cards: List[CricketerResponse] = field(default_factory=list)  # 12 chosen
    cards_selected: bool = False
    current_card_index: int = 0
    score: int = 0
    ready_for_next_round: bool = False


@dataclass 
class GameRoom:
    """Represents a multiplayer game room."""
    room_code: str
    phase: GamePhase = GamePhase.WAITING_FOR_OPPONENT
    player1: Optional[Player] = None
    player2: Optional[Player] = None
    current_round: int = 0
    total_rounds: int = 12
    current_turn_player_id: Optional[str] = None  # Who picks the stat this round
    
    def get_opponent(self, player_id: str) -> Optional[Player]:
        """Get the opponent of a player."""
        if self.player1 and self.player1.player_id == player_id:
            return self.player2
        elif self.player2 and self.player2.player_id == player_id:
            return self.player1
        return None
    
    def get_player(self, player_id: str) -> Optional[Player]:
        """Get a player by ID."""
        if self.player1 and self.player1.player_id == player_id:
            return self.player1
        elif self.player2 and self.player2.player_id == player_id:
            return self.player2
        return None
    
    def both_players_connected(self) -> bool:
        """Check if both players are in the room."""
        return self.player1 is not None and self.player2 is not None
    
    def both_players_selected_cards(self) -> bool:
        """Check if both players have selected their 12 cards."""
        return (
            self.player1 is not None and self.player1.cards_selected and
            self.player2 is not None and self.player2.cards_selected
        )


class MultiplayerGameService:
    """
    Manages all multiplayer game rooms and connections.
    
    This is a singleton-style service that maintains state across all games.
    """
    
    def __init__(self):
        # room_code -> GameRoom
        self.rooms: Dict[str, GameRoom] = {}
        # player_id -> room_code (for quick lookup)
        self.player_rooms: Dict[str, str] = {}
        # websocket -> player_id (for disconnect handling)
        self.websocket_players: Dict[WebSocket, str] = {}
    
    def _generate_room_code(self) -> str:
        """Generate a unique 6-character room code."""
        while True:
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
            if code not in self.rooms:
                return code
    
    def _generate_player_id(self) -> str:
        """Generate a unique player ID."""
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=12))
    
    def create_room(self, player_name: str, websocket: WebSocket) -> tuple[str, str]:
        """
        Create a new game room.
        
        Returns:
            (room_code, player_id)
        """
        room_code = self._generate_room_code()
        player_id = self._generate_player_id()
        
        player = Player(
            player_id=player_id,
            name=player_name,
            websocket=websocket
        )
        
        room = GameRoom(
            room_code=room_code,
            player1=player
        )
        
        self.rooms[room_code] = room
        self.player_rooms[player_id] = room_code
        self.websocket_players[websocket] = player_id
        
        return room_code, player_id
    
    def join_room(self, room_code: str, player_name: str, websocket: WebSocket) -> Optional[tuple[str, str]]:
        """
        Join an existing room.
        
        Returns:
            (player_id, opponent_name) if successful, None if room not found or full
        """
        room = self.rooms.get(room_code.upper())
        
        if not room:
            return None
        
        if room.player2 is not None:
            return None  # Room is full
        
        player_id = self._generate_player_id()
        
        player = Player(
            player_id=player_id,
            name=player_name,
            websocket=websocket
        )
        
        room.player2 = player
        room.phase = GamePhase.SELECTING_CARDS
        
        self.player_rooms[player_id] = room_code
        self.websocket_players[websocket] = player_id
        
        opponent_name = room.player1.name if room.player1 else "Unknown"
        
        return player_id, opponent_name
    
    def get_room_for_player(self, player_id: str) -> Optional[GameRoom]:
        """Get the room a player is in."""
        room_code = self.player_rooms.get(player_id)
        if room_code:
            return self.rooms.get(room_code)
        return None
    
    def get_player_id_for_websocket(self, websocket: WebSocket) -> Optional[str]:
        """Get player ID for a WebSocket connection."""
        return self.websocket_players.get(websocket)
    
    def deal_cards(self, room: GameRoom, all_cricketers: List[CricketerResponse]) -> None:
        """
        Deal 15 random cards to each player.
        
        Args:
            room: The game room
            all_cricketers: List of all available cricketers
        """
        if len(all_cricketers) < 30:
            raise ValueError("Not enough cricketers for multiplayer (need at least 30)")
        
        # Shuffle and split
        shuffled = random.sample(all_cricketers, min(len(all_cricketers), 60))
        
        if room.player1:
            room.player1.dealt_cards = shuffled[:15]
        if room.player2:
            room.player2.dealt_cards = shuffled[15:30]
    
    def select_cards(self, player_id: str, card_ids: List[int]) -> bool:
        """
        Player selects 12 cards from their 15.
        
        Returns:
            True if selection valid, False otherwise
        """
        room = self.get_room_for_player(player_id)
        if not room:
            return False
        
        player = room.get_player(player_id)
        if not player:
            return False
        
        if len(card_ids) != 12:
            return False
        
        # Validate all selected cards are in player's dealt cards
        dealt_card_ids = {card.id for card in player.dealt_cards}
        if not all(cid in dealt_card_ids for cid in card_ids):
            return False
        
        # Set selected cards in order
        player.selected_cards = [
            card for card in player.dealt_cards 
            if card.id in card_ids
        ]
        player.cards_selected = True
        
        return True
    
    def auto_select_cards(self, player_id: str) -> bool:
        """
        Automatically select first 12 cards for a player (timeout).
        """
        room = self.get_room_for_player(player_id)
        if not room:
            return False
        
        player = room.get_player(player_id)
        if not player or player.cards_selected:
            return False
        
        # Select first 12 cards
        player.selected_cards = player.dealt_cards[:12]
        player.cards_selected = True
        return True
    
    def auto_play_turn(self, room: GameRoom) -> dict:
        """
        Automatically play a turn with a random stat (timeout).
        """
        if room.phase != GamePhase.PLAYING:
            return {"error": "Game not in progress"}
        
        stats = ["matches", "runs", "batting_avg", "strike_rate", "wickets", "economy"]
        random_stat = random.choice(stats)
        return self.play_round(room, random_stat)
    
    def start_game(self, room: GameRoom) -> None:
        """Start the game after both players have selected cards."""
        room.phase = GamePhase.PLAYING
        room.current_round = 1
        # Player 1 picks first, then alternate
        room.current_turn_player_id = room.player1.player_id if room.player1 else None
    
    def get_current_cards(self, room: GameRoom) -> tuple[Optional[CricketerResponse], Optional[CricketerResponse]]:
        """Get current cards for both players based on round."""
        idx = room.current_round - 1
        
        p1_card = None
        p2_card = None
        
        if room.player1 and idx < len(room.player1.selected_cards):
            p1_card = room.player1.selected_cards[idx]
        if room.player2 and idx < len(room.player2.selected_cards):
            p2_card = room.player2.selected_cards[idx]
        
        return p1_card, p2_card
    
    def compare_stat(self, stat: str, val1: Optional[float], val2: Optional[float]) -> str:
        """
        Compare a stat between two values.
        
        Returns:
            "player1", "player2", or "draw"
        """
        # Handle economy specially (lower is better, None = infinity)
        if stat == "economy":
            if val1 is None and val2 is None:
                return "draw"
            elif val1 is None:
                return "player2"  # val1's infinity is worse
            elif val2 is None:
                return "player1"  # val2's infinity is worse
            else:
                if val1 < val2:
                    return "player1"
                elif val1 > val2:
                    return "player2"
                else:
                    return "draw"
        else:
            # Higher is better
            v1 = val1 or 0
            v2 = val2 or 0
            
            if v1 > v2:
                return "player1"
            elif v1 < v2:
                return "player2"
            else:
                return "draw"
    
    def play_round(self, room: GameRoom, stat: str) -> dict:
        """
        Play a round with the selected stat.
        
        Returns:
            Dict with round results
        """
        p1_card, p2_card = self.get_current_cards(room)
        
        if not p1_card or not p2_card:
            return {"error": "Cards not available"}
        
        p1_value = getattr(p1_card, stat, None)
        p2_value = getattr(p2_card, stat, None)
        
        winner = self.compare_stat(stat, p1_value, p2_value)
        
        # Update scores
        if winner == "player1" and room.player1:
            room.player1.score += 1
        elif winner == "player2" and room.player2:
            room.player2.score += 1
        # Draw = no points
        
        # Prepare for next round
        room.current_round += 1
        
        # Alternate turns
        if room.current_turn_player_id == room.player1.player_id:
            room.current_turn_player_id = room.player2.player_id if room.player2 else None
        else:
            room.current_turn_player_id = room.player1.player_id if room.player1 else None
        
        # Check if game is over
        is_game_over = room.current_round > room.total_rounds
        if is_game_over:
            room.phase = GamePhase.FINISHED
        
        return {
            "stat": stat,
            "p1_card": p1_card,
            "p2_card": p2_card,
            "p1_value": p1_value,
            "p2_value": p2_value,
            "winner": winner,
            "p1_score": room.player1.score if room.player1 else 0,
            "p2_score": room.player2.score if room.player2 else 0,
            "is_game_over": is_game_over
        }
    
    def get_final_winner(self, room: GameRoom) -> str:
        """Determine the final winner."""
        p1_score = room.player1.score if room.player1 else 0
        p2_score = room.player2.score if room.player2 else 0
        
        if p1_score > p2_score:
            return "player1"
        elif p2_score > p1_score:
            return "player2"
        else:
            return "draw"
    
    def handle_disconnect(self, websocket: WebSocket) -> Optional[tuple[str, GameRoom]]:
        """
        Handle player disconnection.
        
        Returns:
            (player_id, room) if player was in a room, None otherwise
        """
        player_id = self.websocket_players.pop(websocket, None)
        if not player_id:
            return None
        
        room_code = self.player_rooms.pop(player_id, None)
        if not room_code:
            return None
        
        room = self.rooms.get(room_code)
        if not room:
            return None
        
        return player_id, room
    
    def cleanup_room(self, room_code: str) -> None:
        """Remove a room and clean up references."""
        room = self.rooms.pop(room_code, None)
        if room:
            if room.player1:
                self.player_rooms.pop(room.player1.player_id, None)
                self.websocket_players.pop(room.player1.websocket, None)
            if room.player2:
                self.player_rooms.pop(room.player2.player_id, None)
                self.websocket_players.pop(room.player2.websocket, None)


# Global instance
multiplayer_service = MultiplayerGameService()
