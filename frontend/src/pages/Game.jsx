import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { gameApi, analyticsApi } from '../api';
import './Game.css';

// Stat display names - economy is special (lower is better, null = never bowled)
const STAT_CONFIG = {
    matches: { label: 'Matches', lowerBetter: false },
    runs: { label: 'Runs', lowerBetter: false },
    batting_avg: { label: 'Batting Avg', lowerBetter: false },
    strike_rate: { label: 'Strike Rate', lowerBetter: false },
    wickets: { label: 'Wickets', lowerBetter: false },
    economy: { label: 'Economy', lowerBetter: true },
};

// Rarity colors
const RARITY_COLORS = {
    legendary: '#fbbf24',  // Gold
    rare: '#a855f7',       // Purple
    common: '#6b7280',     // Gray
};

function Game() {
    const navigate = useNavigate();

    // Game state
    const [gameId, setGameId] = useState(null);
    const [score, setScore] = useState(0);
    const [playerCard, setPlayerCard] = useState(null);
    const [cpuCard, setCpuCard] = useState(null);
    const [cpuRevealed, setCpuRevealed] = useState(false);
    const [roundsPlayed, setRoundsPlayed] = useState(0);

    // UI state
    const [loading, setLoading] = useState(true);
    const [selectedStat, setSelectedStat] = useState(null);
    const [result, setResult] = useState(null);
    const [message, setMessage] = useState('');
    const [isGameOver, setIsGameOver] = useState(false);
    const [processing, setProcessing] = useState(false);

    // Start game on mount
    useEffect(() => {
        startGame();
    }, []);

    // End game and log analytics when game over
    useEffect(() => {
        if (isGameOver && gameId) {
            // End the game on backend
            gameApi.endGame(gameId)
                .then(data => {
                    console.log('Game ended successfully. Final score:', data.final_score);
                })
                .catch(error => {
                    console.error('Failed to end game:', error);
                });

            // Log to analytics (fire and forget)
            analyticsApi.logGame({
                game_mode: 'single',
                outcome: score > 2 ? 'win' : 'loss',  // Win if score > 2 (best of 5)
                player_score: score,
                opponent_score: roundsPlayed - score,
                rounds_played: roundsPlayed
            });
        }
    }, [isGameOver, gameId, score, roundsPlayed]);

    const startGame = async () => {
        try {
            setLoading(true);
            setIsGameOver(false);
            setScore(0);
            setRoundsPlayed(0);
            setResult(null);
            setSelectedStat(null);
            setCpuRevealed(false);
            setProcessing(false);

            const data = await gameApi.startGame();
            setGameId(data.game_id);
            setPlayerCard(data.player_card);
            setCpuCard(data.cpu_card_hidden);
            setMessage('Select a stat to compare with CPU!');
        } catch (error) {
            console.error('Failed to start game:', error);
            setMessage('Failed to start game. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const handleStatSelect = async (stat) => {
        if (processing || cpuRevealed || !gameId) return;

        setProcessing(true);
        setSelectedStat(stat);

        try {
            const data = await gameApi.playMove(gameId, stat);

            // Reveal CPU card with full stats
            setCpuCard(data.cpu_card);
            setCpuRevealed(true);
            setResult(data.result);
            setScore(data.new_score);
            setRoundsPlayed(prev => prev + 1);  // Track rounds for analytics
            setMessage(data.message);

            if (data.is_game_over) {
                // Game over after delay
                setTimeout(() => {
                    setIsGameOver(true);
                }, 1500);
            } else {
                // Continue to next round after delay
                setTimeout(() => {
                    setPlayerCard(data.next_player_card);
                    setCpuCard(data.next_cpu_card_hidden);
                    setCpuRevealed(false);
                    setSelectedStat(null);
                    setResult(null);
                    setMessage('Select a stat to compare!');
                    setProcessing(false);
                }, 2500);
            }
        } catch (error) {
            console.error('Failed to play move:', error);
            setMessage('Error playing move. Please try again.');
            setProcessing(false);
        }
    };

    const getStatClass = (stat) => {
        if (!result || !selectedStat) return '';
        if (stat !== selectedStat) return '';
        return result === 'win' || result === 'draw' ? 'winner' : 'loser';
    };

    const formatStatValue = (value, stat) => {
        // Handle null economy (never bowled)
        if (value === null || value === undefined) {
            if (stat === 'economy') {
                return '−'; // En-dash for "never bowled"
            }
            return 0;
        }

        if (typeof value === 'number') {
            // Format decimals for specific stats
            if (stat === 'batting_avg' || stat === 'economy' || stat === 'strike_rate') {
                return value.toFixed(2);
            }
            return value;
        }
        return value;
    };

    const getRarityStyle = (rarity) => ({
        borderColor: RARITY_COLORS[rarity] || RARITY_COLORS.common,
        boxShadow: `0 0 20px ${RARITY_COLORS[rarity]}40`,
    });

    if (loading) {
        return (
            <div className="game">
                <div className="loading-container">
                    <div className="spinner"></div>
                    <p className="loading-text">Loading cards...</p>
                </div>
            </div>
        );
    }

    return (
        <div className="game">
            {/* Header */}
            <header className="game-header">
                <div className="game-logo" onClick={() => navigate('/')}>
                    🏏 Cricket Cards
                </div>
                <div className="game-score">
                    <span className="score-label">Score</span>
                    <span className="score-value">{score}</span>
                </div>
            </header>

            {/* Game Arena */}
            <div className="game-arena">
                {/* Cards */}
                <div className="cards-container">
                    {/* Player Card */}
                    {playerCard && (
                        <div
                            className="cricket-card player-card revealed"
                            style={getRarityStyle(playerCard.rarity)}
                        >
                            <div className="card-header">
                                <div className="card-label">Your Card</div>
                                <div className="card-rarity" style={{ color: RARITY_COLORS[playerCard.rarity] }}>
                                    {playerCard.rarity.toUpperCase()}
                                </div>
                                <h2 className="card-name">{playerCard.name}</h2>
                                <div className="card-info">
                                    <span>{playerCard.country}</span>
                                    <span className="card-team">{playerCard.ipl_team}</span>
                                    <span className="card-role">{playerCard.role}</span>
                                </div>
                            </div>
                            <div className="stats-grid">
                                {Object.entries(STAT_CONFIG).map(([stat, config]) => (
                                    <div
                                        key={stat}
                                        className={`stat-item ${selectedStat === stat ? 'selected' : ''} ${getStatClass(stat)} ${processing ? 'disabled' : ''}`}
                                        onClick={() => handleStatSelect(stat)}
                                        id={`player-${stat}`}
                                    >
                                        <div className="stat-name">
                                            {config.label}
                                            {config.lowerBetter && ' ↓'}
                                        </div>
                                        <div className="stat-value">
                                            {formatStatValue(playerCard[stat], stat)}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}

                    {/* VS Indicator */}
                    <div className="vs-indicator">VS</div>

                    {/* CPU Card */}
                    {cpuCard && (
                        <div
                            className={`cricket-card cpu-card ${cpuRevealed ? 'revealed' : 'hidden-card'}`}
                            style={cpuRevealed ? getRarityStyle(cpuCard.rarity) : {}}
                        >
                            <div className="card-header cpu">
                                <div className="card-label">CPU Card</div>
                                {cpuRevealed ? (
                                    <>
                                        <div className="card-rarity" style={{ color: RARITY_COLORS[cpuCard.rarity] }}>
                                            {cpuCard.rarity.toUpperCase()}
                                        </div>
                                        <h2 className="card-name">{cpuCard.name}</h2>
                                        <div className="card-info">
                                            <span>{cpuCard.country}</span>
                                            <span className="card-team">{cpuCard.ipl_team}</span>
                                            <span className="card-role">{cpuCard.role}</span>
                                        </div>
                                    </>
                                ) : (
                                    <>
                                        <div className="mystery-icon">❓</div>
                                        <h2 className="card-name mystery-name">???</h2>
                                        <div className="card-info">
                                            <span className="mystery-text">Hidden</span>
                                        </div>
                                    </>
                                )}
                            </div>
                            <div className="stats-grid">
                                {Object.entries(STAT_CONFIG).map(([stat, config]) => (
                                    <div
                                        key={stat}
                                        className={`stat-item disabled ${getStatClass(stat)}`}
                                        id={`cpu-${stat}`}
                                    >
                                        <div className="stat-name">
                                            {config.label}
                                            {config.lowerBetter && ' ↓'}
                                        </div>
                                        <div className="stat-value">
                                            {cpuRevealed ? (
                                                formatStatValue(cpuCard[stat], stat)
                                            ) : (
                                                <span className="stat-hidden">?</span>
                                            )}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>

                {/* Message */}
                <div className="game-message">
                    <p className={`message-text ${result === 'win' ? 'win' : result === 'lose' ? 'lose' : ''}`}>
                        {message}
                    </p>
                </div>
            </div>

            {/* Game Over Overlay */}
            {isGameOver && (
                <div className="game-over-overlay">
                    <div className="game-over-content">
                        <div className="game-over-icon">💔</div>
                        <h2 className="game-over-title">Game Over!</h2>
                        <div className="game-over-score">
                            <div className="final-score-label">Final Score</div>
                            <div className="final-score-value">{score}</div>
                        </div>
                        <p className="game-over-message">
                            {score === 0
                                ? "Better luck next time! Keep practicing!"
                                : score < 5
                                    ? "Good attempt! Try to beat your score!"
                                    : score < 10
                                        ? "Great game! You're getting good at this!"
                                        : "Amazing! You're a cricket expert!"
                            }
                        </p>
                        <div className="game-actions">
                            <button className="btn btn-primary" onClick={startGame} id="play-again">
                                🔄 Play Again
                            </button>
                            <button className="btn btn-secondary" onClick={() => navigate('/')} id="go-home">
                                🏠 Home
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}

export default Game;
