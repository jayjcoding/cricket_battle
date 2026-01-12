/**
 * Auth Context - Manages authentication state across the app.
 * 
 * This provides:
 * 1. Current user state (logged in or not)
 * 2. Login/Register/Logout functions
 * 3. Token management (stored in localStorage)
 * 
 * Usage:
 *   const { user, login, logout, isAuthenticated } = useAuth();
 */
import { createContext, useContext, useState, useEffect } from 'react';
import { authApi } from '../api';

// Create the context
const AuthContext = createContext(null);

// Token storage key in localStorage
const TOKEN_KEY = 'cricket_cards_token';
const USER_KEY = 'cricket_cards_user';

/**
 * Auth Provider Component
 * Wrap your app with this to provide auth state to all components.
 */
export function AuthProvider({ children }) {
    // State for current user and loading status
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    // Check for existing token on app load
    useEffect(() => {
        const initAuth = async () => {
            const token = localStorage.getItem(TOKEN_KEY);
            const savedUser = localStorage.getItem(USER_KEY);

            if (token && savedUser) {
                try {
                    // Verify token is still valid
                    const userData = await authApi.getProfile();
                    setUser(userData);
                } catch (err) {
                    // Token is invalid or expired - clear it
                    console.log('Token expired, clearing...');
                    localStorage.removeItem(TOKEN_KEY);
                    localStorage.removeItem(USER_KEY);
                }
            }
            setLoading(false);
        };

        initAuth();
    }, []);

    /**
     * Register a new user
     * @param {string} email 
     * @param {string} password 
     * @param {string} displayName - Optional
     * @returns {object} User data
     */
    const register = async (email, password, displayName = null) => {
        setError(null);
        try {
            const response = await authApi.register(email, password, displayName);

            // Save token and user
            localStorage.setItem(TOKEN_KEY, response.access_token);
            localStorage.setItem(USER_KEY, JSON.stringify(response.user));
            setUser(response.user);

            return response.user;
        } catch (err) {
            const message = err.response?.data?.detail || 'Registration failed';
            setError(message);
            throw new Error(message);
        }
    };

    /**
     * Login an existing user
     * @param {string} email 
     * @param {string} password 
     * @returns {object} User data
     */
    const login = async (email, password) => {
        setError(null);
        try {
            const response = await authApi.login(email, password);

            // Save token and user
            localStorage.setItem(TOKEN_KEY, response.access_token);
            localStorage.setItem(USER_KEY, JSON.stringify(response.user));
            setUser(response.user);

            return response.user;
        } catch (err) {
            const message = err.response?.data?.detail || 'Login failed';
            setError(message);
            throw new Error(message);
        }
    };

    /**
     * Logout the current user
     */
    const logout = () => {
        localStorage.removeItem(TOKEN_KEY);
        localStorage.removeItem(USER_KEY);
        setUser(null);
        setError(null);
    };

    /**
     * Update user profile (after game, etc.)
     * @param {object} userData - New user data
     */
    const updateUser = (userData) => {
        setUser(userData);
        localStorage.setItem(USER_KEY, JSON.stringify(userData));
    };

    /**
     * Get the stored auth token
     * @returns {string|null} Token or null
     */
    const getToken = () => {
        return localStorage.getItem(TOKEN_KEY);
    };

    // The value provided to consuming components
    const value = {
        user,                                    // Current user object or null
        loading,                                 // True while checking initial auth
        error,                                   // Error message if any
        isAuthenticated: !!user,                 // Boolean: is user logged in?
        register,                                // Register function
        login,                                   // Login function
        logout,                                  // Logout function
        updateUser,                              // Update user data
        getToken,                                // Get current token
    };

    return (
        <AuthContext.Provider value={value}>
            {children}
        </AuthContext.Provider>
    );
}

/**
 * Hook to use auth context
 * @returns Auth context value
 */
export function useAuth() {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error('useAuth must be used within an AuthProvider');
    }
    return context;
}

export default AuthContext;
