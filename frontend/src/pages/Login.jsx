/**
 * Login Page - Clerk Authentication
 * 
 * Features:
 * - Clerk SignIn component for authentication
 * - Automatic redirect after login
 * - Link to register page
 * - Guest play option
 */
import { useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { SignIn, useUser, useAuth } from '@clerk/clerk-react';
import './Auth.css';

function Login() {
    const navigate = useNavigate();
    const { isSignedIn, isLoaded } = useUser();
    const { getToken } = useAuth();

    // Redirect if already logged in
    useEffect(() => {
        if (isLoaded && isSignedIn) {
            // Sync with backend
            syncWithBackend();
        }
    }, [isSignedIn, isLoaded]);

    const syncWithBackend = async () => {
        try {
            const token = await getToken();
            if (token) {
                // Call our backend to sync user
                const response = await fetch('http://localhost:8000/api/v1/auth/clerk', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });

                if (response.ok) {
                    const data = await response.json();
                    // Store our JWT for API calls
                    localStorage.setItem('token', data.access_token);
                    localStorage.setItem('user', JSON.stringify(data.user));
                    navigate('/');
                }
            }
        } catch (error) {
            console.error('Backend sync error:', error);
            // Still redirect, Clerk auth is valid
            navigate('/');
        }
    };

    if (!isLoaded) {
        return (
            <div className="auth-page">
                <div className="auth-container">
                    <div className="auth-header">
                        <div className="auth-logo">🏏 Cricket Cards</div>
                        <p className="auth-subtitle">Loading...</p>
                    </div>
                </div>
            </div>
        );
    }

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

                {/* Clerk SignIn Component */}
                <div className="clerk-container">
                    <SignIn
                        routing="hash"
                        signUpUrl="/register"
                        afterSignInUrl="/"
                        appearance={{
                            elements: {
                                rootBox: 'clerk-root',
                                card: 'clerk-card',
                                headerTitle: 'clerk-title',
                                headerSubtitle: 'clerk-subtitle',
                                formButtonPrimary: 'clerk-btn',
                                formFieldInput: 'clerk-input',
                                footerActionLink: 'clerk-link',
                                dividerLine: 'clerk-divider',
                                dividerText: 'clerk-divider-text',
                                socialButtonsBlockButton: 'clerk-social-btn',
                            },
                            variables: {
                                colorPrimary: '#22c55e',
                                colorBackground: 'transparent',
                                colorText: '#ffffff',
                                colorTextSecondary: 'rgba(255, 255, 255, 0.7)',
                                colorInputBackground: 'rgba(255, 255, 255, 0.1)',
                                colorInputText: '#ffffff',
                                borderRadius: '12px',
                            }
                        }}
                    />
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
