"""Development indicators in long format: country, iso3, year, indicator, value."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

# key: (World Bank indicator code, display label)
INDICATORS = {
    "gdp_per_capita": ("NY.GDP.PCAP.CD", "GDP per capita (current US$)"),
    "life_expectancy": ("SP.DYN.LE00.IN", "Life expectancy at birth (years)"),
    "energy_use": ("EG.USE.PCAP.KG.OE", "Energy use (kg of oil equivalent per person)"),
}


def load(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path).dropna(subset=["value"])
    df["year"] = df["year"].astype(int)
    return df


def series(df: pd.DataFrame, indicator: str, countries: list[str]) -> list[dict]:
    part = df[(df.indicator == indicator) & df.country.isin(countries)].sort_values("year")
    return [{"country": c, "points": [{"x": int(y), "y": float(v)} for y, v in zip(g.year, g.value)]}
            for c, g in part.groupby("country")]


def scatter(df: pd.DataFrame, x: str, y: str, year: int) -> list[dict]:
    wide = df[df.year == year].pivot_table(index="country", columns="indicator", values="value")
    if x not in wide or y not in wide:
        return []
    wide = wide.dropna(subset=[x, y])
    return [{"country": c, "x": float(r[x]), "y": float(r[y])} for c, r in wide.iterrows()]


def movers(df: pd.DataFrame, indicator: str, start: int, end: int, top: int = 10) -> list[dict]:
    """Countries ranked by percentage change between two years."""
    part = df[(df.indicator == indicator) & df.year.isin([start, end])]
    wide = part.pivot_table(index="country", columns="year", values="value").dropna()
    if start not in wide or end not in wide:
        return []
    change = ((wide[end] - wide[start]) / wide[start] * 100).sort_values(ascending=False)
    return [{"country": c, "change_percent": float(v), "start": float(wide.loc[c, start]), "end": float(wide.loc[c, end])}
            for c, v in change.head(top).items()]
