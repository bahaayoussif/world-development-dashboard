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

The 6 tests pass on Python 3.12. They use a small fixture and the bundled
sample, never the World Bank file, so a data refresh cannot break them.

## Run it with Docker

```bash
docker compose up --build
```

Open http://localhost:8080 (API docs at http://localhost:8000/docs).

Measured on an Apple Silicon Mac with Docker 29.9 and Compose v5.7: a build
from an empty cache plus start-up took 43 seconds, and the images came to
345 MB (backend) and 50 MB (frontend). The page and all four API routes
answered through nginx on port 8080, and the 6 backend tests pass inside the
backend container.

Port 8000 must be free on the host. If another program is already listening on
`127.0.0.1:8000`, Docker still starts, but http://localhost:8000 can reach that
other program instead of this API. The dashboard on port 8080 is not affected.

## How it works

- `app/data.py`: indicator definitions, series, scatter and movers.
- `app/main.py`: `GET /api/meta`, `/api/series`, `/api/scatter`, `/api/movers`.
- `scripts/fetch_worldbank.py`: downloads real data from the World Bank API.
- `data/indicators.csv`: the World Bank data the app uses by default.
- `data/sample_indicators.csv`: invented data, used only if `indicators.csv` is missing, and by the tests.

## The data

The app runs on real World Bank figures (World Development Indicators,
[CC BY 4.0](https://datacatalog.worldbank.org/public-licenses)) stored in
`backend/data/indicators.csv`. The file was downloaded on 3 December 2026 for
2000 to 2023 and holds 13,936 rows for 217 countries:

| Indicator | Rows | Countries |
| --- | ---: | ---: |
| GDP per capita | 5,042 | 214 |
| Life expectancy | 5,208 | 217 |
| Energy use | 3,686 | 178 |

To refresh it or change the years (no account needed, about 4 seconds):

```bash
cd backend
python scripts/fetch_worldbank.py --start 2000 --end 2023
```

Restart the API afterwards, and rebuild the Docker image if you use Docker,
because the image copies the file when it is built. Add indicators by editing
`INDICATORS` in `app/data.py`. Delete `indicators.csv` to fall back to the
invented sample; the page then shows a banner saying so.

## Missing values

Not every country reports every indicator every year. The file simply has no
row for those years, and the app handles them like this:

- **Trend chart:** the line breaks where a year has no value instead of being
  drawn straight across it. A country with nothing for the chosen indicator
  stays in the legend marked "no data". The year axis always covers the whole
  period.
- **Biggest increases:** only countries with a value in both the first and last
  year are ranked, and the card says how many were left out (17 for GDP per
  capita, 70 for energy use, none for life expectancy).
- **Wealth and life expectancy:** only countries with both values in that year
  are plotted (204 of 217 for 2023), and the card says how many are missing.
- **Choice of years:** a year counts only if at least half as many countries
  report in it as in the best year, so one thinly reported latest year cannot
  empty the comparisons. With the current file that rule keeps 2000 and 2023.

## What is real and what is not

- The default data is real. The bundled sample is **invented for fictional countries**.
- The data is a snapshot from the download date above. The World Bank revises its figures, so a fresh download can give different numbers.
- GDP per capita is in current US dollars, not adjusted for inflation, so the biggest increases over 2000 to 2023 partly reflect price changes.
- Energy use is the thinnest indicator: 178 of 217 countries have any values, and between 148 and 177 report in a given year.
- The tests cover the data functions and the API routes on a small fixture and the sample. Nothing tests the download script or the frontend. The page was checked on the default view in a headless browser; a line with a break in it was checked in the API output but not looked at on screen.
