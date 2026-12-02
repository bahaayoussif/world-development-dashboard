# World Development Dashboard

**Portfolio role:** Data Analyst

Income, life expectancy and energy use by country over time: a trend chart for chosen countries, the biggest movers, and wealth plotted against life expectancy.

Stack: Python, FastAPI, React (Vite).

## Run it

Backend (Python 3.10+):

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend (Node 18+), in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The dev server forwards `/api` calls to the backend on port 8000.
Interactive API docs are at http://localhost:8000/docs.

Tests:

```bash
cd backend && pytest
```

## Run it with Docker

```bash
docker compose up --build
```

Open http://localhost:8080 (API docs at http://localhost:8000/docs). The
Docker files were written carefully but could not be built in the environment
that produced this project, so treat the first build as a test.

## How it works

- `app/data.py`: indicator definitions, series, scatter and movers.
- `app/main.py`: `GET /api/meta`, `/api/series`, `/api/scatter`, `/api/movers`.
- `scripts/fetch_worldbank.py`: downloads real data from the World Bank API.

## Use real data

The project runs immediately on a small bundled sample. To switch to real data:

No account needed:

```bash
cd backend
python scripts/fetch_worldbank.py --start 2000 --end 2023
uvicorn app.main:app --reload
```

This writes `data/indicators.csv`, which the API then uses automatically. Add indicators by editing `INDICATORS` in `app/data.py`.

## What is real and what is not

- The bundled data is **invented for fictional countries**.
- `fetch_worldbank.py` was written against the World Bank API's documented format but could not be run from the build environment, so treat its first run as a test.
- Energy-use data has gaps for recent years in the real dataset; the charts simply skip missing values.
