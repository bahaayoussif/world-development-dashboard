"""Download real indicators from the World Bank Open Data API (no key needed).

    python scripts/fetch_worldbank.py --start 2000 --end 2023

Writes data/indicators.csv, which the API uses instead of the invented sample.
Years in which a country reported no value are left out of the file.
Regional aggregates (for example "World" or "Euro area") are removed using the
API's own country list.
"""
import argparse
import sys
from pathlib import Path

import httpx
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.data import INDICATORS  # noqa: E402

API = "https://api.worldbank.org/v2"


def get_all(client: httpx.Client, url: str, **params) -> list[dict]:
    rows, page = [], 1
    while True:
        res = client.get(url, params={"format": "json", "per_page": 5000, "page": page, **params})
        res.raise_for_status()
        meta, data = res.json()
        rows += data or []
        if page >= meta["pages"]:
            return rows
        page += 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=2000)
    parser.add_argument("--end", type=int, default=2023)
    args = parser.parse_args()
    out = Path(__file__).resolve().parents[1] / "data" / "indicators.csv"
    with httpx.Client(timeout=60) as client:
        real = {c["id"] for c in get_all(client, f"{API}/country") if c["region"]["value"] != "Aggregates"}
        records = []
        for key, (code, _) in INDICATORS.items():
            print(f"Fetching {code}...")
            for r in get_all(client, f"{API}/country/all/indicator/{code}", date=f"{args.start}:{args.end}"):
                if r["countryiso3code"] in real and r["value"] is not None:
                    records.append((r["country"]["value"], r["countryiso3code"], int(r["date"]), key, r["value"]))
    table = pd.DataFrame(records, columns=["country", "iso3", "year", "indicator", "value"])
    table.sort_values(["country", "indicator", "year"]).to_csv(out, index=False)
    print(f"Wrote {len(records):,} rows to {out}")
