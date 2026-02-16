# MarketPulse

Investment news aggregation and research dashboard for active individual investors focused on US markets.

## Features (Phase 1 MVP)

- **News Aggregation** - RSS feed ingestion from 15+ financial news sources (Reuters, CNBC, MarketWatch, WSJ, Seeking Alpha, etc.)
- **Smart Categorization** - Automatic sector classification and ticker detection for all articles
- **Investment Themes** - Custom thematic tagging engine (SaaSapocalypse, Defense Supercycle, Nuclear Renaissance, etc.)
- **Relevance Scoring** - Articles scored 0-100 based on watchlist match, sector, theme, source credibility, and recency
- **Urgency Detection** - Automatic flagging of breaking/market-moving news (earnings surprises, M&A, FDA decisions, Fed actions)
- **Watchlist Management** - Track tickers grouped by sector with related news filtering
- **Sector Heatmap** - Visual overview of news volume and sentiment per sector
- **Trending Tickers** - Top mentioned tickers across all sources in last 24 hours
- **Dark/Light Mode** - Full theme support with persistent preference

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18 + TypeScript + Vite |
| Styling | Tailwind CSS v4 |
| Charts | Recharts |
| State | Zustand + TanStack Query |
| Backend | FastAPI (Python) |
| Database | PostgreSQL |
| Cache | Redis |

## Quick Start

### With Docker Compose

```bash
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs

### Manual Setup

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
# Set up PostgreSQL and Redis, then:
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### Fetch News

After starting the app, trigger feed ingestion:

```bash
curl -X POST http://localhost:8000/api/ingest
```

Or click the refresh button in the dashboard top bar.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/news | Paginated news feed with filters |
| GET | /api/news/trending | Trending tickers (24h) |
| GET | /api/news/urgent | Urgent/breaking news |
| GET | /api/watchlist | List watchlisted tickers |
| POST | /api/watchlist | Add ticker to watchlist |
| GET | /api/sectors | Sector stats (count + sentiment) |
| GET | /api/themes | List investment themes |
| POST | /api/themes | Create custom theme |
| GET | /api/feeds | List RSS feeds |
| POST | /api/ingest | Trigger feed ingestion |
| GET | /api/health | Health check |

## Project Structure

```
MarketPulse/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI route handlers
│   │   ├── core/         # Config, database setup
│   │   ├── models/       # SQLAlchemy ORM models
│   │   ├── schemas/      # Pydantic request/response schemas
│   │   └── services/     # Business logic (ingestion, scoring, detection)
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/          # API client
│   │   ├── components/   # Reusable UI components
│   │   ├── pages/        # Page components
│   │   ├── stores/       # Zustand stores
│   │   └── lib/          # Utilities
│   ├── Dockerfile
│   └── package.json
└── docker-compose.yml
```
