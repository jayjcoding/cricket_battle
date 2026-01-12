"""
Game service - business logic for the cricket card game.
Updated for IPL stats with economy = None handling.
"""
from sqlalchemy.orm import Session
from typing import Optional, Dict
import uuid

from app.models.cricketer import Cricketer
from app.services.cricketer_service import CricketerService
from app.schemas.game import (
    GameState, GameStartResponse, PlayMoveRequest, 
    PlayMoveResponse, StatType
)
from app.schemas.cricketer import CricketerResponse, CricketerCard


# In-memory game storage (can be replaced with Redis later)
active_games: Dict[str, dict] = {}


class GameService:
    """
    Service class for game logic.
    Can be extended for WebSocket real-time updates.
    """
    
    # Stats where lower is better (will be inverted for comparison)
    # Economy: lower is better, but None (never bowled) = infinity = worst
    INVERTED_STATS = {"economy"}
    
    def __init__(self, db: Session):
        self.db = db
        self.cricketer_service = CricketerService(db)
    
    def start_new_game(self) -> Optional[GameStartResponse]:
        """Start a new game and return initial state."""
        # Get two random cricketers
        player_card, cpu_card = self.cricketer_service.get_two_random()
        
        if not player_card or not cpu_card:
            return None
        
        # Create game ID
        game_id = str(uuid.uuid4())
        
        # Store game state
        active_games[game_id] = {
            "score": 0,
            "player_card_id": player_card.id,
            "cpu_card_id": cpu_card.id,
            "used_card_ids": [player_card.id, cpu_card.id],
            "is_game_over": False
        }
        
        return GameStartResponse(
            game_id=game_id,
            message="Game started! Select a stat to compare with CPU.",
            player_card=CricketerResponse.model_validate(player_card),
            cpu_card_hidden=CricketerCard.model_validate(cpu_card)
        )
    
    def _compare_values(self, player_val: Optional[float], cpu_val: Optional[float], stat: str) -> str:
        """
        Compare two stat values and return result.
        Handles None economy (never bowled = infinity = worst for economy comparison).
        """
        if stat == "economy":
            # For economy: lower is better, None = infinity (worst)
            # Player None vs CPU None = draw
            # Player None vs CPU value = CPU wins (player's infinity is worse)
            # Player value vs CPU None = Player wins
            # Both have values = lower wins
            
            if player_val is None and cpu_val is None:
                return "draw"
            elif player_val is None:
                return "lose"  # Player's infinity economy is worse
            elif cpu_val is None:
                return "win"   # CPU's infinity economy is worse
            else:
                if player_val < cpu_val:
                    return "win"
                elif player_val > cpu_val:
                    return "lose"
                else:
                    return "draw"
        else:
            # For all other stats: higher is better
            p_val = player_val or 0
            c_val = cpu_val or 0
            
            if p_val > c_val:
                return "win"
            elif p_val < c_val:
                return "lose"
            else:
                return "draw"
    
    def play_move(self, request: PlayMoveRequest) -> Optional[PlayMoveResponse]:
        """Process a player's move - compare selected stat."""
        game_id = request.game_id
        selected_stat = request.selected_stat
        
        # Check if game exists
        if game_id not in active_games:
            return None
        
        game = active_games[game_id]
        
        if game["is_game_over"]:
            return None
        
        # Get current cards
        player_card = self.cricketer_service.get_by_id(game["player_card_id"])
        cpu_card = self.cricketer_service.get_by_id(game["cpu_card_id"])
        
        if not player_card or not cpu_card:
            return None
        
        # Get stat values
        player_value = getattr(player_card, selected_stat)
        cpu_value = getattr(cpu_card, selected_stat)
        
        # Compare values
        result = self._compare_values(player_value, cpu_value, selected_stat)
        
        # Format display values for message
        def format_val(val):
            if val is None:
                return "∞ (never bowled)"
            return val
        
        # Determine outcome
        if result == "draw":
            message = f"It's a draw! Both have {selected_stat}: {format_val(player_value)}"
            game["score"] += 1  # Draw counts as a win
            is_game_over = False
        elif result == "win":
            game["score"] += 1
            message = f"You win this round! Your {selected_stat} ({format_val(player_value)}) beats CPU's ({format_val(cpu_value)})"
            is_game_over = False
        else:  # lose
            message = f"Game Over! CPU's {selected_stat} ({format_val(cpu_value)}) beats yours ({format_val(player_value)})"
            is_game_over = True
            game["is_game_over"] = True
        
        # Prepare response
        response_data = {
            "player_card": CricketerResponse.model_validate(player_card),
            "cpu_card": CricketerResponse.model_validate(cpu_card),
            "selected_stat": selected_stat,
            "player_value": player_value,
            "cpu_value": cpu_value,
            "result": result,
            "new_score": game["score"],
            "is_game_over": is_game_over,
            "message": message
        }
        
        # If game continues, get next cards
        if not is_game_over:
            next_player, next_cpu = self.cricketer_service.get_two_random(
                exclude_ids=game["used_card_ids"]
            )
            
            if next_player and next_cpu:
                game["player_card_id"] = next_player.id
                game["cpu_card_id"] = next_cpu.id
                game["used_card_ids"].extend([next_player.id, next_cpu.id])
                
                response_data["next_player_card"] = CricketerResponse.model_validate(next_player)
                response_data["next_cpu_card_hidden"] = CricketerCard.model_validate(next_cpu)
            else:
                # No more cards available - player wins!
                response_data["is_game_over"] = True
                response_data["message"] = f"Congratulations! You've beaten all cards! Final score: {game['score']}"
                game["is_game_over"] = True
        
        return PlayMoveResponse(**response_data)
    
    def get_game_state(self, game_id: str) -> Optional[dict]:
        """Get current game state."""
        return active_games.get(game_id)
    
    def end_game(self, game_id: str, user=None) -> Optional[int]:
        """End a game and return final score."""
        if game_id in active_games:
            score = active_games[game_id]["score"]
            won_rounds = score  # Since every point is a win or draw (which counts as win)
            
            # Update user stats if user is provided
            if user:
                from app.services.auth_service import AuthService
                auth_service = AuthService(self.db)
                auth_service.update_game_stats(user, score, won_rounds)
            
            del active_games[game_id]
            return score
        return None
