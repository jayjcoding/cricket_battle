# Cricket Cards Game

A web-based cricket card comparison game built with FastAPI (Python) and React.

## Project Structure

```
Backend/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── api/          # API routes
│   │   ├── core/         # Config, database
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── services/     # Business logic
│   │   ├── main.py       # App entry point
│   │   └── seed_data.py  # Initial data
│   └── requirements.txt
│
└── frontend/             # React + Vite frontend
    └── src/
        ├── api/          # API client
        ├── pages/        # Page components
        ├── App.jsx       # Main app
        └── index.css     # Global styles
```

## Getting Started

### Backend Setup

1. Create and activate virtual environment:
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the server:
```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`
- API docs: `http://localhost:8000/docs`

### Frontend Setup

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Run the development server:
```bash
npm run dev
```

The app will be available at `http://localhost:5173`

## How to Play

1. Click "Play Now" on the home screen
2. You'll see your cricket card with 6 stats and the CPU's card (stats hidden)
3. Click on a stat to compare with the CPU
4. If your stat is better, you score a point and continue
5. If CPU's stat is better, game over!
6. Try to beat your high score!

## Stats Explained

- **Batting Avg**: Higher is better
- **Bowling Avg**: Lower is better
- **Strike Rate**: Higher is better
- **Economy**: Lower is better
- **Catches**: Higher is better
- **Matches**: Higher is better

## Future Enhancements

- [ ] WebSocket support for real-time gameplay
- [ ] PostgreSQL database for production
- [ ] User authentication
- [ ] Leaderboard
- [ ] Multiplayer mode
- [ ] More cricketers
