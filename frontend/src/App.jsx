/**
 * App.jsx - Main application component with routing and auth.
 * 
 * Structure:
 * - AuthProvider wraps everything (provides auth state to all pages)
 * - Router handles navigation between pages
 * 
 * Routes:
 * - /            → Home page
 * - /game        → Single player game (vs CPU)
 * - /multiplayer → Multiplayer game (vs Friend)
 * - /login       → Login page
 * - /register    → Register page
 */
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import Home from './pages/Home';
import Game from './pages/Game';
import Multiplayer from './pages/Multiplayer';
import Login from './pages/Login';
import Register from './pages/Register';
import './index.css';

function App() {
  return (
    // AuthProvider must wrap Router so auth is available everywhere
    <AuthProvider>
      <Router>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/game" element={<Game />} />
          <Route path="/multiplayer" element={<Multiplayer />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;

