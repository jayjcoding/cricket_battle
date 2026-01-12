/**
 * Login Page - User authentication form.
 * 
 * Features:
 * - Email and password input
 * - Error handling
 * - Link to register page
 * - Redirect to home/game after login
 */
import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Auth.css';

function Login() {
    const navigate = useNavigate();
    const { login, isAuthenticated } = useAuth();

    // Form state
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    // Redirect if already logged in
    if (isAuthenticated) {
        navigate('/');
        return null;
    }

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            await login(email, password);
            navigate('/');  // Redirect to home after login
        } catch (err) {
            setError(err.message || 'Login failed. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="auth-page">
            <div className="auth-container">
                {/* Header */}
                <div className="auth-header">
                    <div className="auth-logo" onClick={() => navigate('/')}>
                        🏏 Cricket Cards
                    </div>
                    <h1 className="auth-title">Welcome Back!</h1>
                    <p className="auth-subtitle">Login to continue your cricket journey</p>
                </div>

                {/* Error message */}
                {error && (
                    <div className="auth-error">
                        <span className="error-icon">⚠️</span>
                        {error}
                    </div>
                )}

                {/* Login form */}
                <form className="auth-form" onSubmit={handleSubmit}>
                    <div className="form-group">
                        <label htmlFor="email">Email</label>
                        <input
                            type="email"
                            id="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            placeholder="your@email.com"
                            required
                            autoComplete="email"
                        />
                    </div>

                    <div className="form-group">
                        <label htmlFor="password">Password</label>
                        <input
                            type="password"
                            id="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            placeholder="••••••••"
                            required
                            autoComplete="current-password"
                            minLength={6}
                        />
                    </div>

                    <button
                        type="submit"
                        className="auth-btn"
                        disabled={loading}
                    >
                        {loading ? (
                            <>
                                <span className="spinner-small"></span>
                                Logging in...
                            </>
                        ) : (
                            'Login'
                        )}
                    </button>
                </form>

                {/* Register link */}
                <div className="auth-footer">
                    <p>
                        Don't have an account?{' '}
                        <Link to="/register" className="auth-link">
                            Create one
                        </Link>
                    </p>
                </div>

                {/* Guest play option */}
                <div className="auth-guest">
                    <div className="divider">
                        <span>or</span>
                    </div>
                    <button
                        className="guest-btn"
                        onClick={() => navigate('/game')}
                    >
                        Continue as Guest
                    </button>
                    <p className="guest-note">
                        Play without an account (scores won't be saved)
                    </p>
                </div>
            </div>
        </div>
    );
}

export default Login;
