# MarketPulse

Investment news aggregation and research dashboard for active individual investors focused on US markets.

## Features (Phase 1 MVP)

- **News Aggregation** - RSS feed ingestion with 15 default feeds (Reuters, CNBC, MarketWatch, WSJ, Seeking Alpha, etc.)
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
| Frontend | React 19 + TypeScript + Vite |
| Styling | Tailwind CSS v4 |
| Charts | Recharts |
| State | Zustand + TanStack Query |
| Backend | FastAPI (Python) |
| Database | PostgreSQL |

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
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Use Python 3.12. Some of the pinned packages do not install on newer versions.

The backend needs PostgreSQL. By default it connects to `localhost:5432` with the
user, password and database name `marketpulse`. To start one that matches:

```bash
docker compose up -d db
```

Or create them in a PostgreSQL of your own:

```bash
sudo -u postgres psql -c "CREATE ROLE marketpulse LOGIN CREATEDB PASSWORD 'marketpulse'"
sudo -u postgres createdb -O marketpulse marketpulse
```

For other connection details, copy `backend/.env.example` to `backend/.env` and edit it.
The tables, default feeds, themes and watchlist are created on first start.

**Frontend** (Node.js 20.19+ or 22.12+):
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

Or click the refresh button in the dashboard top bar. Feeds are fetched only when you
ask for it, not on a schedule. Feeds that could not be fetched show a red icon on the
RSS Feeds page.

### Run the Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

The ingestion tests need PostgreSQL. They create and use a separate `marketpulse_test`
database. Set `TEST_DATABASE_URL` to use another one; its name must end in `_test`.

Type check, build and lint the frontend:

```bash
cd frontend
npm run build
npm run lint
```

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
│   ├── tests/            # Backend tests
│   ├── Dockerfile
│   ├── requirements-dev.txt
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
