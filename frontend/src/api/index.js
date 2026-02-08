/**
 * API Client - Handles all HTTP requests to the backend.
 * 
 * This includes:
 * - Auth API (register, login, profile)
 * - Game API (start, play, end)
 * - Cricketer API (list, get)
 * 
 * The axios instance automatically attaches the auth token to all requests.
 */
import axios from 'axios';

// API base URL - can be configured via environment variable
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

// Token storage key (same as AuthContext)
const TOKEN_KEY = 'cricket_cards_token';

// Create axios instance with defaults
const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

/**
 * Axios interceptor - automatically adds auth token to all requests.
 * 
 * This runs before every request and:
 * 1. Gets the token from localStorage
 * 2. Adds it to the Authorization header
 * 
 * This way, you don't have to manually add the token to each API call!
 */
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem(TOKEN_KEY);
        if (token) {
            // "Bearer" is the standard prefix for JWT tokens
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

/**
 * Response interceptor - handles common errors.
 * 
 * If we get a 401 (Unauthorized), it means the token is invalid/expired.
 * We could auto-logout the user here.
 */
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            // Token is invalid - you might want to redirect to login
            console.log('Unauthorized - token may be expired');
            // Could dispatch a logout action here
        }
        return Promise.reject(error);
    }
);


// =============================================================================
// AUTH API
// =============================================================================

export const authApi = {
    /**
     * Register a new user
     * @param {string} email 
     * @param {string} password 
     * @param {string|null} displayName 
     * @returns {Promise} { access_token, token_type, user }
     */
    register: async (email, password, displayName = null) => {
        const response = await api.post('/auth/register', {
            email,
            password,
            display_name: displayName,
        });
        return response.data;
    },

    /**
     * Login with email and password
     * @param {string} email 
     * @param {string} password 
     * @returns {Promise} { access_token, token_type, user }
     */
    login: async (email, password) => {
        const response = await api.post('/auth/login', {
            email,
            password,
        });
        return response.data;
    },

    /**
     * Get current user's profile
     * @returns {Promise} User object
     */
    getProfile: async () => {
        const response = await api.get('/auth/me');
        return response.data;
    },

    /**
     * Update current user's profile
     * @param {object} data - { display_name, avatar_url }
     * @returns {Promise} Updated user object
     */
    updateProfile: async (data) => {
        const response = await api.put('/auth/me', data);
        return response.data;
    },

    /**
     * Verify if current token is valid
     * @returns {Promise} { message, success }
     */
    verifyToken: async () => {
        const response = await api.get('/auth/verify');
        return response.data;
    },

    /**
     * Request a password reset email
     * @param {string} email - User's email address
     * @returns {Promise} { message, success }
     */
    forgotPassword: async (email) => {
        const response = await api.post('/auth/forgot-password', { email });
        return response.data;
    },

    /**
     * Reset password with token from email
     * @param {string} token - Reset token from email link
     * @param {string} newPassword - New password to set
     * @returns {Promise} { message, success }
     */
    resetPassword: async (token, newPassword) => {
        const response = await api.post('/auth/reset-password', {
            token,
            new_password: newPassword,
        });
        return response.data;
    },
};


// =============================================================================
// GAME API
// =============================================================================

export const gameApi = {
    /**
     * Start a new game
     * @returns {Promise} Game start response with player and CPU cards
     */
    startGame: async () => {
        const response = await api.post('/game/start');
        return response.data;
    },

    /**
     * Play a move - select a stat to compare
     * @param {string} gameId - Current game ID
     * @param {string} selectedStat - The stat to compare
     * @returns {Promise} Play result with comparison and next cards
     */
    playMove: async (gameId, selectedStat) => {
        const response = await api.post('/game/play', {
            game_id: gameId,
            selected_stat: selectedStat,
        });
        return response.data;
    },

    /**
     * End the current game
     * @param {string} gameId - Current game ID
     * @returns {Promise} Final score
     */
    endGame: async (gameId) => {
        const response = await api.delete(`/game/${gameId}`);
        return response.data;
    },

    /**
     * Get game state (for reconnection)
     * @param {string} gameId - Current game ID
     * @returns {Promise} Current game state
     */
    getGameState: async (gameId) => {
        const response = await api.get(`/game/${gameId}/state`);
        return response.data;
    },
};


// =============================================================================
// LEADERBOARD API (Future)
// =============================================================================

export const leaderboardApi = {
    /**
     * Get top scores
     * @param {number} limit - Number of entries to return
     * @returns {Promise} Array of leaderboard entries
     */
    getTopScores: async (limit = 10) => {
        const response = await api.get(`/leaderboard?limit=${limit}`);
        return response.data;
    },
};


// =============================================================================
// CRICKETER API
// =============================================================================

export const cricketerApi = {
    getAll: async () => {
        const response = await api.get('/cricketers');
        return response.data;
    },

    getById: async (id) => {
        const response = await api.get(`/cricketers/${id}`);
        return response.data;
    },
};


// =============================================================================
// ANALYTICS API
// =============================================================================

export const analyticsApi = {
    /**
     * Log a completed game session for analytics
     * @param {object} sessionData - { game_mode, outcome, player_score, opponent_score, rounds_played }
     * @returns {Promise} Logged session
     */
    logGame: async (sessionData) => {
        try {
            const response = await api.post('/analytics/log', sessionData);
            return response.data;
        } catch (error) {
            // Don't fail the game if analytics fails
            console.warn('Analytics logging failed:', error);
            return null;
        }
    },

    /**
     * Get analytics summary
     * @returns {Promise} Analytics data
     */
    getSummary: async () => {
        const response = await api.get('/analytics/summary');
        return response.data;
    },

    /**
     * Get daily statistics
     * @param {number} days - Number of days to look back
     * @returns {Promise} Daily stats array
     */
    getDaily: async (days = 7) => {
        const response = await api.get(`/analytics/daily?days=${days}`);
        return response.data;
    },
};

export default api;

