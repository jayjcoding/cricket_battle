/**
 * Multiplayer Game Page - WebSocket-based 1v1 cricket card game.
 * 
 * Flow:
 * 1. Create or join a room
 * 2. Wait for opponent
 * 3. Select 11 cards from 15 dealt
 * 4. Play 11 rounds, alternating who picks the stat
 * 5. Winner is who wins more rounds
 */
import { useState, useEffect, useRef, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Multiplayer.css';

// WebSocket URL
const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/api/v1/ws/multiplayer';

// Stat display config
const STAT_CONFIG = {
    matches: { label: 'Matches', lowerBetter: false },
    runs: { label: 'Runs', lowerBetter: false },
    batting_avg: { label: 'Batting Avg', lowerBetter: false },
    strike_rate: { label: 'Strike Rate', lowerBetter: false },
    wickets: { label: 'Wickets', lowerBetter: false },
    economy: { label: 'Economy', lowerBetter: true },
};

// Game phases
const PHASE = {
    LOBBY: 'lobby',
    WAITING: 'waiting',
    SELECTING: 'selecting',
    PLAYING: 'playing',
    GAME_OVER: 'game_over',
    DISCONNECTED: 'disconnected',
};

function Multiplayer() {
    const navigate = useNavigate();
    const { user, isAuthenticated } = useAuth();
    const wsRef = useRef(null);

    // Connection state
    const [connected, setConnected] = useState(false);
    const [phase, setPhase] = useState(PHASE.LOBBY);
    const [error, setError] = useState('');

    // Room state
    const [roomCode, setRoomCode] = useState('');
    const [joinCode, setJoinCode] = useState('');
    const [playerName, setPlayerName] = useState('');
    const [opponentName, setOpponentName] = useState('');

    // Card selection state
    const [dealtCards, setDealtCards] = useState([]);
    const [selectedCardIds, setSelectedCardIds] = useState(new Set());

    // Game state
    const [roundNumber, setRoundNumber] = useState(0);
    const [totalRounds, setTotalRounds] = useState(11);
    const [myCard, setMyCard] = useState(null);
    const [opponentCard, setOpponentCard] = useState(null);
    const [myTurn, setMyTurn] = useState(false);
    const [myScore, setMyScore] = useState(0);
    const [opponentScore, setOpponentScore] = useState(0);
    const [roundResult, setRoundResult] = useState(null);
    const [gameResult, setGameResult] = useState(null);
    const [message, setMessage] = useState('');

    // Initialize player name
    useEffect(() => {
        if (isAuthenticated && user) {
            setPlayerName(user.display_name || user.email.split('@')[0]);
        } else {
            setPlayerName('Player' + Math.floor(Math.random() * 1000));
        }
    }, [isAuthenticated, user]);

    // WebSocket connection
    const connectWebSocket = useCallback(() => {
        if (wsRef.current?.readyState === WebSocket.OPEN) return;

        const ws = new WebSocket(WS_URL);
        wsRef.current = ws;

        ws.onopen = () => {
            console.log('WebSocket connected');
            setConnected(true);
            setError('');
        };

        ws.onclose = () => {
            console.log('WebSocket disconnected');
            setConnected(false);
        };

        ws.onerror = (err) => {
            console.error('WebSocket error:', err);
            setError('Connection error. Please try again.');
        };

        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            handleMessage(data);
        };
    }, []);

    // Handle incoming WebSocket messages
    const handleMessage = (data) => {
        console.log('WS Message:', data);

        switch (data.type) {
            case 'room_created':
                setRoomCode(data.room_code);
                setPhase(PHASE.WAITING);
                setMessage('Waiting for opponent to join...');
                break;

            case 'room_joined':
                setRoomCode(data.room_code);
                setOpponentName(data.opponent_name);
                setMessage(`Joined room! Playing against ${data.opponent_name}`);
                break;

            case 'opponent_joined':
                setOpponentName(data.opponent_name);
                setMessage(`${data.opponent_name} joined! Dealing cards...`);
                break;

            case 'cards_dealt':
                setDealtCards(data.cards);
                setPhase(PHASE.SELECTING);
                setMessage('Select 11 cards from your 15 to play with');
                break;

            case 'cards_selected':
                setMessage('Cards selected! Waiting for opponent...');
                break;

            case 'waiting_for_opponent':
                setMessage(data.message);
                break;

            case 'both_players_ready':
                setMessage(data.message);
                break;

            case 'round_start':
                setPhase(PHASE.PLAYING);
                setRoundNumber(data.round_number);
                setTotalRounds(data.total_rounds);
                setMyCard(data.your_card);
                setOpponentCard(data.opponent_card_hidden);
                setMyTurn(data.your_turn);
                setMyScore(data.your_score);
                setOpponentScore(data.opponent_score);
                setRoundResult(null);
                setMessage(data.your_turn ? 'Your turn! Select a stat' : "Opponent's turn...");
                break;

            case 'round_result':
                setRoundResult(data);
                setOpponentCard(data.opponent_card);
                setMyScore(data.your_score);
                setOpponentScore(data.opponent_score);
                setMessage(data.message);
                break;

            case 'game_over':
                setPhase(PHASE.GAME_OVER);
                setGameResult(data);
                setMessage(data.message);
                break;

            case 'player_disconnected':
                setPhase(PHASE.DISCONNECTED);
                setMessage(data.message);
                break;

            case 'error':
                setError(data.message);
                break;

            case 'pong':
                // Keep-alive response
                break;

            default:
                console.log('Unknown message type:', data.type);
        }
    };

    // Send message to WebSocket
    const send = (data) => {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
            wsRef.current.send(JSON.stringify(data));
        }
    };

    // Create room
    const handleCreateRoom = () => {
        connectWebSocket();
        setTimeout(() => {
            send({ type: 'create_room', player_name: playerName });
        }, 500);
    };

    // Join room
    const handleJoinRoom = () => {
        if (!joinCode.trim()) {
            setError('Please enter a room code');
            return;
        }
        connectWebSocket();
        setTimeout(() => {
            send({ type: 'join_room', room_code: joinCode.toUpperCase(), player_name: playerName });
        }, 500);
    };

    // Toggle card selection
    const toggleCardSelection = (cardId) => {
        setSelectedCardIds(prev => {
            const newSet = new Set(prev);
            if (newSet.has(cardId)) {
                newSet.delete(cardId);
            } else if (newSet.size < 11) {
                newSet.add(cardId);
            }
            return newSet;
        });
    };

    // Confirm card selection
    const confirmSelection = () => {
        if (selectedCardIds.size !== 11) {
            setError('Please select exactly 11 cards');
            return;
        }
        send({ type: 'select_cards', selected_card_ids: Array.from(selectedCardIds) });
    };

    // Select a stat
    const selectStat = (stat) => {
        if (!myTurn || roundResult) return;
        send({ type: 'select_stat', stat });
    };

    // Format stat value
    const formatStat = (value, stat) => {
        if (value === null || value === undefined) {
            return stat === 'economy' ? '−' : '0';
        }
        if (['batting_avg', 'economy', 'strike_rate'].includes(stat)) {
            return value.toFixed(2);
        }
        return value;
    };

    // Play again
    const playAgain = () => {
        setPhase(PHASE.LOBBY);
        setRoomCode('');
        setJoinCode('');
        setOpponentName('');
        setDealtCards([]);
        setSelectedCardIds(new Set());
        setRoundNumber(0);
        setMyCard(null);
        setOpponentCard(null);
        setMyScore(0);
        setOpponentScore(0);
        setRoundResult(null);
        setGameResult(null);
        setError('');
    };

    // Cleanup on unmount
    useEffect(() => {
        return () => {
            if (wsRef.current) {
                wsRef.current.close();
            }
        };
    }, []);

    // Keep-alive ping
    useEffect(() => {
        const interval = setInterval(() => {
            if (wsRef.current?.readyState === WebSocket.OPEN) {
                send({ type: 'ping' });
            }
        }, 30000);
        return () => clearInterval(interval);
    }, []);

    // =======================================================================
    // RENDER
    // =======================================================================

    return (
        <div className="multiplayer">
            {/* Header */}
            <header className="mp-header">
                <div className="mp-logo" onClick={() => navigate('/')}>
                    🏏 Cricket Cards
                </div>
                <div className="mp-score">
                    {phase === PHASE.PLAYING && (
                        <>
                            <span className="score-you">You: {myScore}</span>
                            <span className="score-vs">vs</span>
                            <span className="score-opponent">{opponentName}: {opponentScore}</span>
                        </>
                    )}
                </div>
            </header>

            {/* Error message */}
            {error && (
                <div className="mp-error">
                    {error}
                    <button onClick={() => setError('')}>×</button>
                </div>
            )}

            {/* LOBBY PHASE */}
            {phase === PHASE.LOBBY && (
                <div className="mp-lobby">
                    <h1>Play with Friend</h1>
                    <p className="mp-subtitle">Create a room or join an existing one</p>

                    <div className="mp-name-input">
                        <label>Your Name</label>
                        <input
                            type="text"
                            value={playerName}
                            onChange={(e) => setPlayerName(e.target.value)}
                            maxLength={20}
                        />
                    </div>

                    <div className="mp-lobby-options">
                        <div className="mp-option">
                            <h3>Create Room</h3>
                            <p>Start a new game and invite a friend</p>
                            <button className="btn btn-primary" onClick={handleCreateRoom}>
                                Create Room
                            </button>
                        </div>

                        <div className="mp-option-divider">OR</div>

                        <div className="mp-option">
                            <h3>Join Room</h3>
                            <p>Enter a room code to join</p>
                            <input
                                type="text"
                                placeholder="Room Code"
                                value={joinCode}
                                onChange={(e) => setJoinCode(e.target.value.toUpperCase())}
                                maxLength={6}
                                className="mp-code-input"
                            />
                            <button className="btn btn-secondary" onClick={handleJoinRoom}>
                                Join Room
                            </button>
                        </div>
                    </div>

                    <button className="btn btn-ghost" onClick={() => navigate('/')}>
                        ← Back to Home
                    </button>
                </div>
            )}

            {/* WAITING PHASE */}
            {phase === PHASE.WAITING && (
                <div className="mp-waiting">
                    <h2>Room Created!</h2>
                    <div className="mp-room-code">
                        <span className="code-label">Share this code:</span>
                        <span className="code-value">{roomCode}</span>
                    </div>
                    <div className="mp-waiting-spinner"></div>
                    <p>{message}</p>
                    <button className="btn btn-ghost" onClick={() => { navigate('/'); }}>
                        Cancel
                    </button>
                </div>
            )}

            {/* SELECTING PHASE */}
            {phase === PHASE.SELECTING && (
                <div className="mp-selecting">
                    <h2>Select Your Team</h2>
                    <p className="selection-info">
                        Choose <strong>11 cards</strong> from your 15 to play with
                        <span className="selection-count">({selectedCardIds.size}/11 selected)</span>
                    </p>

                    <div className="mp-cards-grid">
                        {dealtCards.map(card => (
                            <div
                                key={card.id}
                                className={`mp-card-select ${selectedCardIds.has(card.id) ? 'selected' : ''}`}
                                onClick={() => toggleCardSelection(card.id)}
                            >
                                <div className="card-rarity" style={{ color: getRarityColor(card.rarity) }}>
                                    {card.rarity.toUpperCase()}
                                </div>
                                <div className="card-name">{card.name}</div>
                                <div className="card-team">{card.ipl_team}</div>
                                <div className="card-role">{card.role}</div>
                                {selectedCardIds.has(card.id) && (
                                    <div className="card-check">✓</div>
                                )}
                            </div>
                        ))}
                    </div>

                    <button
                        className="btn btn-primary btn-large"
                        onClick={confirmSelection}
                        disabled={selectedCardIds.size !== 11}
                    >
                        Confirm Selection ({selectedCardIds.size}/11)
                    </button>
                </div>
            )}

            {/* PLAYING PHASE */}
            {phase === PHASE.PLAYING && (
                <div className="mp-playing">
                    <div className="round-info">
                        Round {roundNumber} of {totalRounds}
                    </div>

                    <div className="mp-cards-arena">
                        {/* Your Card */}
                        <div className="mp-game-card your-card">
                            <div className="card-label">Your Card</div>
                            {myCard && (
                                <>
                                    <div className="card-rarity" style={{ color: getRarityColor(myCard.rarity) }}>
                                        {myCard.rarity.toUpperCase()}
                                    </div>
                                    <h3 className="card-name">{myCard.name}</h3>
                                    <div className="card-meta">
                                        {myCard.country} • {myCard.ipl_team}
                                    </div>
                                    <div className="card-stats">
                                        {Object.entries(STAT_CONFIG).map(([stat, config]) => (
                                            <div
                                                key={stat}
                                                className={`stat-row ${myTurn && !roundResult ? 'clickable' : ''} ${roundResult?.selected_stat === stat ? 'selected' : ''}`}
                                                onClick={() => myTurn && !roundResult && selectStat(stat)}
                                            >
                                                <span className="stat-label">
                                                    {config.label}
                                                    {config.lowerBetter && ' ↓'}
                                                </span>
                                                <span className="stat-value">
                                                    {formatStat(myCard[stat], stat)}
                                                </span>
                                            </div>
                                        ))}
                                    </div>
                                </>
                            )}
                        </div>

                        <div className="vs-badge">VS</div>

                        {/* Opponent Card */}
                        <div className={`mp-game-card opponent-card ${roundResult ? 'revealed' : ''}`}>
                            <div className="card-label">{opponentName}'s Card</div>
                            {opponentCard && (
                                <>
                                    {roundResult && (
                                        <div className="card-rarity" style={{ color: getRarityColor(opponentCard.rarity) }}>
                                            {opponentCard.rarity?.toUpperCase()}
                                        </div>
                                    )}
                                    <h3 className="card-name">{opponentCard.name}</h3>
                                    <div className="card-meta">
                                        {opponentCard.country} • {opponentCard.ipl_team}
                                    </div>
                                    <div className="card-stats">
                                        {Object.entries(STAT_CONFIG).map(([stat, config]) => (
                                            <div
                                                key={stat}
                                                className={`stat-row ${roundResult?.selected_stat === stat ? 'selected' : ''}`}
                                            >
                                                <span className="stat-label">
                                                    {config.label}
                                                    {config.lowerBetter && ' ↓'}
                                                </span>
                                                <span className="stat-value">
                                                    {roundResult
                                                        ? formatStat(opponentCard[stat], stat)
                                                        : '?'
                                                    }
                                                </span>
                                            </div>
                                        ))}
                                    </div>
                                </>
                            )}
                        </div>
                    </div>

                    <div className={`mp-message ${roundResult?.winner === 'you' ? 'win' : roundResult?.winner === 'opponent' ? 'lose' : ''}`}>
                        {message}
                    </div>

                    {myTurn && !roundResult && (
                        <div className="turn-indicator">
                            👆 Click a stat on your card to compare!
                        </div>
                    )}
                </div>
            )}

            {/* GAME OVER PHASE */}
            {(phase === PHASE.GAME_OVER || phase === PHASE.DISCONNECTED) && (
                <div className="mp-game-over">
                    <div className={`game-over-icon ${gameResult?.winner === 'you' ? 'winner' : gameResult?.winner === 'opponent' ? 'loser' : 'draw'}`}>
                        {gameResult?.winner === 'you' ? '🏆' : gameResult?.winner === 'opponent' ? '😔' : '🤝'}
                    </div>
                    <h2>
                        {phase === PHASE.DISCONNECTED
                            ? 'Game Ended'
                            : gameResult?.winner === 'you'
                                ? 'You Won!'
                                : gameResult?.winner === 'opponent'
                                    ? 'You Lost'
                                    : "It's a Draw!"
                        }
                    </h2>
                    {gameResult && (
                        <div className="final-score">
                            <span>You: {gameResult.your_score}</span>
                            <span>-</span>
                            <span>{opponentName}: {gameResult.opponent_score}</span>
                        </div>
                    )}
                    <p className="game-over-message">{message}</p>
                    <div className="game-over-actions">
                        <button className="btn btn-primary" onClick={playAgain}>
                            Play Again
                        </button>
                        <button className="btn btn-secondary" onClick={() => navigate('/')}>
                            Home
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
}

// Helper function
function getRarityColor(rarity) {
    const colors = {
        legendary: '#fbbf24',
        rare: '#a855f7',
        common: '#6b7280',
    };
    return colors[rarity] || colors.common;
}

export default Multiplayer;
