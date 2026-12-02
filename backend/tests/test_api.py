import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import data
from app.main import SAMPLE, app, table

client = TestClient(app)


@pytest.fixture(autouse=True)
def use_sample(monkeypatch):
    """Pin the API to the bundled sample, even if real data has been downloaded."""
    monkeypatch.setenv("INDICATORS_CSV", str(SAMPLE))
    table.cache_clear()
    yield
    table.cache_clear()

DF = pd.DataFrame(
    [("X", "XXX", 2000, "gdp_per_capita", 100.0), ("X", "XXX", 2010, "gdp_per_capita", 150.0),
     ("Y", "YYY", 2000, "gdp_per_capita", 200.0), ("Y", "YYY", 2010, "gdp_per_capita", 220.0),
     ("X", "XXX", 2010, "life_expectancy", 70.0), ("Y", "YYY", 2010, "life_expectancy", 75.0),
     ("X", "XXX", 2005, "energy_use", 5.0), ("Z", "ZZZ", 2000, "gdp_per_capita", 0.0),
     ("Z", "ZZZ", 2010, "gdp_per_capita", 90.0)],
    columns=["country", "iso3", "year", "indicator", "value"])


def test_movers_ranks_by_percent_change():
    rows = data.movers(DF, "gdp_per_capita", 2000, 2010)
    assert [r["country"] for r in rows] == ["X", "Y"]
    assert rows[0]["change_percent"] == 50.0


def test_scatter_needs_both_indicators():
    assert len(data.scatter(DF, "gdp_per_capita", "life_expectancy", 2010)) == 2
    assert data.scatter(DF, "gdp_per_capita", "life_expectancy", 2000) == []


def test_series_marks_missing_years():
    x, y = data.series(DF, "gdp_per_capita", ["X", "Y", "Nowhere"])
    assert [p["x"] for p in x["points"]] == list(range(2000, 2011))
    assert x["points"][0]["y"] == 100.0 and x["points"][5]["y"] is None and x["points"][10]["y"] == 150.0
    # A country with no values for the indicator is still returned, with every year empty.
    (only,) = data.series(DF, "energy_use", ["Y"])
    assert only["country"] == "Y" and all(p["y"] is None for p in only["points"])


def test_movers_skip_countries_without_both_years():
    # Z starts at zero, so it has no percentage change; energy use has one year only.
    assert len(data.compared(DF, "gdp_per_capita", 2000, 2010)) == 2
    assert data.movers(DF, "energy_use", 2000, 2010) == []
    assert data.movers(DF, "gdp_per_capita", 2000, 2000) == []


def test_year_choices_ignore_thin_years():
    assert data.year_span(DF, "gdp_per_capita") == [2000, 2010]
    assert data.year_span(DF, "nope") == []
    assert data.scatter_year(DF, "gdp_per_capita", "life_expectancy") == 2010
    assert data.scatter_year(DF, "gdp_per_capita", "nope") is None


def test_endpoints():
    meta = client.get("/api/meta").json()
    assert len(meta["indicators"]) == 3 and meta["is_sample"]
    two = ",".join(meta["countries"][:2])
    series = client.get("/api/series", params={"indicator": "life_expectancy", "countries": two}).json()["series"]
    assert len(series) == 2 and series[0]["points"][0]["x"] == meta["years"][0]
    assert client.get("/api/series", params={"indicator": "nope", "countries": two}).status_code == 404
    scatter = client.get("/api/scatter", params={"x": "gdp_per_capita", "y": "life_expectancy"}).json()
    assert scatter["year"] == meta["years"][1] and len(scatter["points"]) == scatter["total"] == len(meta["countries"])
    start, end = meta["indicators"][0]["years"]
    movers = client.get("/api/movers", params={"indicator": "gdp_per_capita", "start": start, "end": end}).json()
    assert movers["compared"] == movers["total"] and len(movers["movers"]) == 10
