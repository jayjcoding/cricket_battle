/**
 * Home Page - Landing page with auth-aware navigation.
 * 
 * Shows:
 * - Login/Register buttons if not authenticated
 * - User info and Logout if authenticated
 * - Play button to start game
 */
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Home.css';

function Home() {
    const navigate = useNavigate();
    const { user, isAuthenticated, logout, loading } = useAuth();

    const handlePlay = () => {
        navigate('/game');
    };

    const handleLogout = () => {
        logout();
    };

    return (
        <div className="home">
            {/* Auth Header */}
            <header className="home-header">
                {loading ? (
                    <div className="auth-loading">Loading...</div>
                ) : isAuthenticated ? (
                    <div className="user-menu">
                        <div className="user-info">
                            <span className="user-avatar">👤</span>
                            <span className="user-name">{user.display_name || user.email}</span>
                        </div>
                        <div className="user-stats">
                            <span className="stat">🏆 High Score: {user.high_score}</span>
                            <span className="stat">🎮 Games: {user.games_played}</span>
                        </div>
                        <button className="auth-btn-small" onClick={handleLogout}>
                            Logout
                        </button>
                    </div>
                ) : (
                    <div className="auth-buttons">
                        <button
                            className="auth-btn-small auth-btn-outline"
                            onClick={() => navigate('/login')}
                        >
                            Login
                        </button>
                        <button
                            className="auth-btn-small"
                            onClick={() => navigate('/register')}
                        >
                            Sign Up
                        </button>
                    </div>
                )}
            </header>

            <div className="home-content animate-slide-up">
                {/* Cricket Logo */}
                <div className="home-logo">🏏</div>

                {/* Title */}
                <h1 className="home-title">
                    Cricket
                    <span className="highlight">Cards</span>
                </h1>

                {/* Subtitle */}
                <p className="home-subtitle">
                    Test your cricket knowledge! Compare stats with the CPU and
                    see how long you can keep your winning streak alive.
                </p>

                {/* Welcome message for logged in users */}
                {isAuthenticated && (
                    <div className="welcome-message">
                        Welcome back, <strong>{user.display_name || 'Champion'}</strong>!
                        Ready to beat your high score of <span className="highlight-score">{user.high_score}</span>?
                    </div>
                )}

                {/* Play Button */}
                <button
                    className="btn btn-primary btn-large play-button"
                    onClick={handlePlay}
                    id="play-button"
                >
                    <span className="btn-icon">▶</span>
                    Play vs CPU
                </button>

                {/* Multiplayer Button */}
                <button
                    className="btn btn-secondary btn-large play-button multiplayer-btn"
                    onClick={() => navigate('/multiplayer')}
                    id="multiplayer-button"
                >
                    <span className="btn-icon">👥</span>
                    Play with Friend
                </button>

                {!isAuthenticated && (
                    <p className="guest-hint">
                        Playing as guest? <a onClick={() => navigate('/register')}>Sign up</a> to save your scores!
                    </p>
                )}

                {/* Features */}
                <div className="home-features">
                    <div className="feature-item">
                        <span className="feature-icon">🃏</span>
                        <span>150+ IPL Stars</span>
                    </div>
                    <div className="feature-item">
                        <span className="feature-icon">📊</span>
                        <span>6 Stats to Compare</span>
                    </div>
                    <div className="feature-item">
                        <span className="feature-icon">🎯</span>
                        <span>Beat the CPU</span>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default Home;
