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
     ("X", "XXX", 2010, "life_expectancy", 70.0), ("Y", "YYY", 2010, "life_expectancy", 75.0)],
    columns=["country", "iso3", "year", "indicator", "value"])


def test_movers_ranks_by_percent_change():
    rows = data.movers(DF, "gdp_per_capita", 2000, 2010)
    assert [r["country"] for r in rows] == ["X", "Y"]
    assert rows[0]["change_percent"] == 50.0


def test_scatter_needs_both_indicators():
    assert len(data.scatter(DF, "gdp_per_capita", "life_expectancy", 2010)) == 2
    assert data.scatter(DF, "gdp_per_capita", "life_expectancy", 2000) == []


def test_endpoints():
    meta = client.get("/api/meta").json()
    assert len(meta["indicators"]) == 3 and meta["is_sample"]
    two = ",".join(meta["countries"][:2])
    series = client.get("/api/series", params={"indicator": "life_expectancy", "countries": two}).json()["series"]
    assert len(series) == 2 and series[0]["points"][0]["x"] == meta["years"][0]
    assert client.get("/api/series", params={"indicator": "nope", "countries": two}).status_code == 404
