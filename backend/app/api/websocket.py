"""
WebSocket API for multiplayer games.

This handles real-time communication between players.
"""
import json
import asyncio
from typing import Dict
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.multiplayer_service import multiplayer_service, GamePhase
from app.services.cricketer_service import CricketerService
from app.schemas.cricketer import CricketerResponse

router = APIRouter(prefix="/ws", tags=["websocket"])

# Timer storage: room_code -> {"selection": Task, "turn": Task}
room_timers: Dict[str, Dict[str, asyncio.Task]] = {}


async def send_json(websocket: WebSocket, data: dict):
    """Send JSON data to a WebSocket."""
    await websocket.send_text(json.dumps(data))


async def send_error(websocket: WebSocket, message: str):
    """Send an error message."""
    await send_json(websocket, {"type": "error", "message": message})


def get_hidden_card_info(card: CricketerResponse) -> dict:
    """Get card info with hidden stats (for opponent's card when NOT your turn)."""
    return {
        "id": card.id,
        "name": card.name,
        "country": card.country,
        "role": card.role,
        "ipl_team": card.ipl_team,
        "rarity": card.rarity
    }


def get_fully_hidden_card() -> dict:
    """Get fully hidden card info (for opponent's card when it IS your turn)."""
    return {
        "id": "hidden",
        "name": "???",
        "country": "???",
        "role": "???",
        "ipl_team": "???",
        "rarity": "common"
    }


def cancel_room_timer(room_code: str, timer_type: str):
    """Cancel a specific timer for a room."""
    if room_code in room_timers and timer_type in room_timers[room_code]:
        room_timers[room_code][timer_type].cancel()
        del room_timers[room_code][timer_type]


def cancel_all_room_timers(room_code: str):
    """Cancel all timers for a room."""
    if room_code in room_timers:
        for timer in room_timers[room_code].values():
            timer.cancel()
        del room_timers[room_code]


@router.websocket("/multiplayer")
async def multiplayer_websocket(websocket: WebSocket):
    """
    WebSocket endpoint for multiplayer games.
    
    Message flow:
    1. Client connects
    2. Client sends create_room or join_room
    3. When both players joined, server deals cards
    4. Players select 11 cards each
    5. Game plays 11 rounds
    6. Winner determined
    """
    await websocket.accept()
    
    # We need a database session for fetching cricketers
    # Since WebSocket handlers don't work with Depends the same way,
    # we'll create a session when needed
    from app.core.database import SessionLocal
    
    player_id = None
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
            except json.JSONDecodeError:
                await send_error(websocket, "Invalid JSON")
                continue
            
            msg_type = message.get("type")
            
            # Handle ping/pong for keep-alive
            if msg_type == "ping":
                await send_json(websocket, {"type": "pong"})
                continue
            
            # =================================================================
            # ROOM CREATION
            # =================================================================
            if msg_type == "create_room":
                player_name = message.get("player_name", "Player")
                room_code, player_id = multiplayer_service.create_room(player_name, websocket)
                
                await send_json(websocket, {
                    "type": "room_created",
                    "room_code": room_code,
                    "player_id": player_id
                })
                continue
            
            # =================================================================
            # ROOM JOINING
            # =================================================================
            if msg_type == "join_room":
                room_code = message.get("room_code", "")
                player_name = message.get("player_name", "Player")
                
                result = multiplayer_service.join_room(room_code, player_name, websocket)
                
                if not result:
                    await send_error(websocket, "Room not found or full")
                    continue
                
                player_id, opponent_name = result
                room = multiplayer_service.get_room_for_player(player_id)
                
                # Notify joiner
                await send_json(websocket, {
                    "type": "room_joined",
                    "room_code": room_code.upper(),
                    "player_id": player_id,
                    "opponent_name": opponent_name
                })
                
                # Notify room creator that opponent joined
                if room and room.player1:
                    await send_json(room.player1.websocket, {
                        "type": "opponent_joined",
                        "opponent_name": player_name
                    })
                
                # Deal cards to both players
                if room:
                    db = SessionLocal()
                    try:
                        cricketer_service = CricketerService(db)
                        all_cricketers = cricketer_service.get_all()
                        cricketer_responses = [
                            CricketerResponse.model_validate(c) for c in all_cricketers
                        ]
                        
                        multiplayer_service.deal_cards(room, cricketer_responses)
                        
                        # Send cards to both players
                        if room.player1:
                            await send_json(room.player1.websocket, {
                                "type": "cards_dealt",
                                "cards": [c.model_dump() for c in room.player1.dealt_cards]
                            })
                        if room.player2:
                            await send_json(room.player2.websocket, {
                                "type": "cards_dealt",
                                "cards": [c.model_dump() for c in room.player2.dealt_cards]
                            })
                    finally:
                        db.close()
                    
                    # Start 60-second selection timer
                    async def selection_timeout(rc: str):
                        try:
                            await asyncio.sleep(60)
                            r = multiplayer_service.rooms.get(rc)
                            if not r or r.phase != GamePhase.SELECTING_CARDS:
                                return
                            # Auto-select for players who haven't selected
                            for p in [r.player1, r.player2]:
                                if p and not p.cards_selected:
                                    multiplayer_service.auto_select_cards(p.player_id)
                                    await send_json(p.websocket, {
                                        "type": "auto_selected",
                                        "message": "Time's up! Cards auto-selected."
                                    })
                            # Start game if both ready
                            if r.both_players_selected_cards():
                                multiplayer_service.start_game(r)
                                for p in [r.player1, r.player2]:
                                    if p:
                                        await send_json(p.websocket, {
                                            "type": "both_players_ready",
                                            "message": "Game starting..."
                                        })
                                await send_round_start(r)
                        except asyncio.CancelledError:
                            pass
                    
                    if room_code not in room_timers:
                        room_timers[room_code] = {}
                    room_timers[room_code]["selection"] = asyncio.create_task(
                        selection_timeout(room_code)
                    )
                
                continue
            
            # =================================================================
            # CARD SELECTION
            # =================================================================
            if msg_type == "select_cards":
                if not player_id:
                    await send_error(websocket, "Not in a room")
                    continue
                
                card_ids = message.get("selected_card_ids", [])
                
                if len(card_ids) != 12:
                    await send_error(websocket, "Must select exactly 12 cards")
                    continue
                
                success = multiplayer_service.select_cards(player_id, card_ids)
                
                if not success:
                    await send_error(websocket, "Invalid card selection")
                    continue
                
                room = multiplayer_service.get_room_for_player(player_id)
                
                await send_json(websocket, {
                    "type": "cards_selected",
                    "message": "Cards selected successfully"
                })
                
                if room:
                    # Check if both players have selected
                    if room.both_players_selected_cards():
                        # Cancel selection timer
                        cancel_room_timer(room.room_code, "selection")
                        
                        # Start the game
                        multiplayer_service.start_game(room)
                        
                        # Notify both players
                        for player in [room.player1, room.player2]:
                            if player:
                                await send_json(player.websocket, {
                                    "type": "both_players_ready",
                                    "message": "Both players ready! Game starting..."
                                })
                        
                        # Send first round
                        await send_round_start(room)
                    else:
                        # Notify opponent is still selecting
                        opponent = room.get_opponent(player_id)
                        if opponent:
                            await send_json(opponent.websocket, {
                                "type": "waiting_for_opponent",
                                "message": "Opponent has selected their cards. Waiting for you..."
                            })
                        await send_json(websocket, {
                            "type": "waiting_for_opponent", 
                            "message": "Waiting for opponent to select cards..."
                        })
                
                continue
            
            # =================================================================
            # STAT SELECTION (GAMEPLAY)
            # =================================================================
            if msg_type == "select_stat":
                if not player_id:
                    await send_error(websocket, "Not in a room")
                    continue
                
                room = multiplayer_service.get_room_for_player(player_id)
                
                if not room or room.phase != GamePhase.PLAYING:
                    await send_error(websocket, "Game not in progress")
                    continue
                
                # Check if it's this player's turn
                if room.current_turn_player_id != player_id:
                    await send_error(websocket, "Not your turn")
                    continue
                
                stat = message.get("stat")
                valid_stats = ["matches", "runs", "batting_avg", "strike_rate", "wickets", "economy"]
                
                if stat not in valid_stats:
                    await send_error(websocket, f"Invalid stat. Choose from: {valid_stats}")
                    continue
                
                # Cancel turn timer
                cancel_room_timer(room.room_code, "turn")
                
                # Play the round
                result = multiplayer_service.play_round(room, stat)
                
                if "error" in result:
                    await send_error(websocket, result["error"])
                    continue
                
                # Send results to both players
                await send_round_results(room, result, player_id)
                
                continue
            
            # =================================================================
            # READY FOR NEXT ROUND (CONTINUE)
            # =================================================================
            if msg_type == "ready_for_next_round":
                if not player_id:
                    await send_error(websocket, "Not in a room")
                    continue
                
                room = multiplayer_service.get_room_for_player(player_id)
                if not room:
                    continue
                
                player = room.get_player(player_id)
                if player:
                    player.ready_for_next_round = True
                    
                    # Check if both players are ready
                    p1_ready = room.player1.ready_for_next_round if room.player1 else False
                    p2_ready = room.player2.ready_for_next_round if room.player2 else False
                    
                    if p1_ready and p2_ready:
                        # Reset ready flags
                        if room.player1: room.player1.ready_for_next_round = False
                        if room.player2: room.player2.ready_for_next_round = False
                        
                        # Start next round
                        await send_round_start(room)
                    else:
                        # Notify the other player that this player is waiting
                        opponent = room.get_opponent(player_id)
                        if opponent:
                            await send_json(opponent.websocket, {
                                "type": "waiting_for_continue",
                                "message": "Opponent is ready! Waiting for you..."
                            })
                
                continue
            
            # Unknown message type
            await send_error(websocket, f"Unknown message type: {msg_type}")
    
    except WebSocketDisconnect:
        # Handle disconnection
        disconnect_result = multiplayer_service.handle_disconnect(websocket)
        
        if disconnect_result:
            disconnected_player_id, room = disconnect_result
            
            # Notify opponent
            opponent = room.get_opponent(disconnected_player_id)
            if opponent:
                try:
                    await send_json(opponent.websocket, {
                        "type": "player_disconnected",
                        "message": "Opponent has disconnected. Game ended."
                    })
                except:
                    pass
            
            # Cancel all timers for this room
            cancel_all_room_timers(room.room_code)
            
            # Clean up room
            multiplayer_service.cleanup_room(room.room_code)


async def send_round_start(room):
    """Send round start info to both players."""
    p1_card, p2_card = multiplayer_service.get_current_cards(room)
    
    if not p1_card or not p2_card or not room.player1 or not room.player2:
        return
    
    p1_is_active = room.current_turn_player_id == room.player1.player_id
    p2_is_active = room.current_turn_player_id == room.player2.player_id
    
    # Send to player 1
    # If P1 is active (choosing), hide opponent card completely
    # If P1 is waiting, show opponent card info (but still hide stats)
    await send_json(room.player1.websocket, {
        "type": "round_start",
        "round_number": room.current_round,
        "total_rounds": room.total_rounds,
        "your_card": p1_card.model_dump(),
        "opponent_card_hidden": get_fully_hidden_card() if p1_is_active else get_hidden_card_info(p2_card),
        "your_turn": p1_is_active,
        "your_score": room.player1.score,
        "opponent_score": room.player2.score
    })
    
    # Send to player 2
    await send_json(room.player2.websocket, {
        "type": "round_start",
        "round_number": room.current_round,
        "total_rounds": room.total_rounds,
        "your_card": p2_card.model_dump(),
        "opponent_card_hidden": get_fully_hidden_card() if p2_is_active else get_hidden_card_info(p1_card),
        "your_turn": p2_is_active,
        "your_score": room.player2.score,
        "opponent_score": room.player1.score
    })
    
    # Start 20-second turn timer
    async def turn_timeout(room_code: str, round_num: int):
        try:
            await asyncio.sleep(20)
            r = multiplayer_service.rooms.get(room_code)
            if not r or r.phase != GamePhase.PLAYING or r.current_round != round_num:
                return
            # Auto-play turn
            result = multiplayer_service.auto_play_turn(r)
            if "error" not in result:
                # Notify about auto-play
                for p in [r.player1, r.player2]:
                    if p:
                        await send_json(p.websocket, {
                            "type": "auto_played",
                            "message": "Time's up! Stat auto-selected."
                        })
                await send_round_results(r, result, "auto")
        except asyncio.CancelledError:
            pass
    
    if room.room_code not in room_timers:
        room_timers[room.room_code] = {}
    cancel_room_timer(room.room_code, "turn")
    room_timers[room.room_code]["turn"] = asyncio.create_task(
        turn_timeout(room.room_code, room.current_round)
    )


async def send_round_results(room, result: dict, stat_picker_id: str):
    """Send round results to both players."""
    if not room.player1 or not room.player2:
        return
    
    is_game_over = result["is_game_over"]
    
    # Determine winner from each player's perspective
    winner_id = None
    if result["winner"] == "player1":
        winner_id = room.player1.player_id
    elif result["winner"] == "player2":
        winner_id = room.player2.player_id
    
    # Send to player 1
    p1_winner = "you" if winner_id == room.player1.player_id else ("opponent" if winner_id else "draw")
    
    await send_json(room.player1.websocket, {
        "type": "round_result",
        "round_number": room.current_round - 1,  # Already incremented
        "selected_stat": result["stat"],
        "your_value": result["p1_value"],
        "opponent_value": result["p2_value"],
        "your_card": result["p1_card"].model_dump(),
        "opponent_card": result["p2_card"].model_dump(),
        "winner": p1_winner,
        "your_score": result["p1_score"],
        "opponent_score": result["p2_score"],
        "message": get_result_message(result["stat"], p1_winner, result["p1_value"], result["p2_value"])
    })
    
    # Send to player 2
    p2_winner = "you" if winner_id == room.player2.player_id else ("opponent" if winner_id else "draw")
    
    await send_json(room.player2.websocket, {
        "type": "round_result",
        "round_number": room.current_round - 1,
        "selected_stat": result["stat"],
        "your_value": result["p2_value"],
        "opponent_value": result["p1_value"],
        "your_card": result["p2_card"].model_dump(),
        "opponent_card": result["p1_card"].model_dump(),
        "winner": p2_winner,
        "your_score": result["p2_score"],
        "opponent_score": result["p1_score"],
        "message": get_result_message(result["stat"], p2_winner, result["p2_value"], result["p1_value"])
    })
    
    # If game over, send game over message
    if is_game_over:
        final_winner = multiplayer_service.get_final_winner(room)
        
        p1_final = "you" if final_winner == "player1" else ("opponent" if final_winner == "player2" else "draw")
        p2_final = "you" if final_winner == "player2" else ("opponent" if final_winner == "player1" else "draw")
        
        await send_json(room.player1.websocket, {
            "type": "game_over",
            "winner": p1_final,
            "your_score": result["p1_score"],
            "opponent_score": result["p2_score"],
            "message": get_game_over_message(p1_final, result["p1_score"], result["p2_score"])
        })
        
        await send_json(room.player2.websocket, {
            "type": "game_over",
            "winner": p2_final,
            "your_score": result["p2_score"],
            "opponent_score": result["p1_score"],
            "message": get_game_over_message(p2_final, result["p2_score"], result["p1_score"])
        })
        
        # Clean up the room
        multiplayer_service.cleanup_room(room.room_code)
    else:
        # Do not automatically start next round
        # Wait for players to click "Continue"
        pass


def get_result_message(stat: str, winner: str, your_value, opponent_value) -> str:
    """Generate a human-readable result message."""
    stat_names = {
        "matches": "Matches",
        "runs": "Runs", 
        "batting_avg": "Batting Average",
        "strike_rate": "Strike Rate",
        "wickets": "Wickets",
        "economy": "Economy"
    }
    
    stat_name = stat_names.get(stat, stat)
    
    def format_val(v):
        if v is None:
            return "N/A"
        return v
    
    if winner == "you":
        return f"You win! Your {stat_name} ({format_val(your_value)}) beats opponent's ({format_val(opponent_value)})"
    elif winner == "opponent":
        return f"Opponent wins! Their {stat_name} ({format_val(opponent_value)}) beats yours ({format_val(your_value)})"
    else:
        return f"It's a draw! Both have {stat_name}: {format_val(your_value)}"


def get_game_over_message(winner: str, your_score: int, opponent_score: int) -> str:
    """Generate game over message."""
    if winner == "you":
        return f"🎉 Congratulations! You won {your_score}-{opponent_score}!"
    elif winner == "opponent":
        return f"😔 You lost {your_score}-{opponent_score}. Better luck next time!"
    else:
        return f"🤝 It's a tie! {your_score}-{opponent_score}"
