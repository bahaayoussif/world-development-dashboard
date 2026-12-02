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

The 3 tests pass on Python 3.12 and always use the bundled sample, whether or
not real data has been downloaded.

## Run it with Docker

```bash
docker compose up --build
```

Open http://localhost:8080 (API docs at http://localhost:8000/docs).

Measured on an Apple Silicon Mac with Docker 29.9 and Compose v5.7: a build
from an empty cache plus start-up took 43 seconds, and the images came to
345 MB (backend) and 50 MB (frontend). The page and all four API routes
answered through nginx on port 8080, and the 3 backend tests pass inside the
backend container.

Port 8000 must be free on the host. If another program is already listening on
`127.0.0.1:8000`, Docker still starts, but http://localhost:8000 can reach that
other program instead of this API. The dashboard on port 8080 is not affected.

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

A run on 3 December 2026 for 2000 to 2023 took about 4 seconds and wrote
13,936 rows for 217 countries:

| Indicator | Rows | Countries |
| --- | ---: | ---: |
| GDP per capita | 5,042 | 214 |
| Life expectancy | 5,208 | 217 |
| Energy use | 3,686 | 178 |

The file is ignored by git. The Docker image copies whatever is in
`backend/data` when it is built, so rebuild after downloading if you want the
containers to serve real data.

## What is real and what is not

- The bundled data is **invented for fictional countries**.
- `fetch_worldbank.py` has been run once against the live World Bank API (figures above). The API's contents change over time, so your row counts may differ.
- Energy-use data has gaps in the real dataset: 178 of 217 countries have any values, and between 148 and 177 countries report in a given year. The charts simply skip missing values.
- The tests cover the sample data and the API routes. Nothing tests the download script or the frontend, and the frontend was only checked by building it and loading the page over HTTP, not in a browser.
