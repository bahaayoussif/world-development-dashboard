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

# Shown first when the data has them; otherwise the first few names are used.
DEFAULT_COUNTRIES = ["China", "India", "United States", "Nigeria"]


def load(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path).dropna(subset=["value"])
    df["year"] = df["year"].astype(int)
    return df


def default_countries(df: pd.DataFrame, count: int = 4) -> list[str]:
    names = sorted(df.country.unique().tolist())
    return [c for c in DEFAULT_COUNTRIES if c in names] or names[:count]


def well_covered(counts: pd.Series, share: float = 0.5) -> list[int]:
    """Years whose country count is at least `share` of the best year's."""
    if counts.empty:
        return []
    return sorted(int(y) for y in counts[counts >= counts.max() * share].index)


def year_span(df: pd.DataFrame, indicator: str) -> list[int]:
    """First and last year in which the indicator is reported widely enough to compare countries."""
    years = well_covered(df[df.indicator == indicator].groupby("year").country.nunique())
    return [years[0], years[-1]] if years else []


def series(df: pd.DataFrame, indicator: str, countries: list[str]) -> list[dict]:
    """One entry per known country, in the order asked for, with a point for every year.

    Years without a reported value have y set to None so a chart can leave a gap.
    """
    if df.empty:
        return []
    known = set(df.country.unique())
    wanted = [c for c in dict.fromkeys(countries) if c in known]
    years = range(int(df.year.min()), int(df.year.max()) + 1)
    part = df[(df.indicator == indicator) & df.country.isin(wanted)]
    values = {(c, int(y)): float(v) for c, y, v in zip(part.country, part.year, part.value)}
    return [{"country": c, "points": [{"x": y, "y": values.get((c, y))} for y in years]} for c in wanted]


def scatter_year(df: pd.DataFrame, x: str, y: str) -> int | None:
    """Latest year in which enough countries report both indicators."""
    wide = df[df.indicator.isin([x, y])].pivot_table(index=["country", "year"], columns="indicator", values="value")
    if x not in wide or y not in wide:
        return None
    years = well_covered(wide.dropna(subset=[x, y]).groupby("year").size())
    return years[-1] if years else None


def scatter(df: pd.DataFrame, x: str, y: str, year: int) -> list[dict]:
    wide = df[df.year == year].pivot_table(index="country", columns="indicator", values="value")
    if x not in wide or y not in wide:
        return []
    wide = wide.dropna(subset=[x, y])
    return [{"country": c, "x": float(r[x]), "y": float(r[y])} for c, r in wide.iterrows()]


def compared(df: pd.DataFrame, indicator: str, start: int, end: int) -> pd.DataFrame:
    """Countries with a usable value in both years; the rest cannot be given a percentage change."""
    part = df[(df.indicator == indicator) & df.year.isin([start, end])]
    wide = part.pivot_table(index="country", columns="year", values="value").dropna()
    if start == end or start not in wide or end not in wide:
        return wide.iloc[0:0]
    return wide[wide[start] > 0]


def movers(df: pd.DataFrame, indicator: str, start: int, end: int, top: int = 10) -> list[dict]:
    """Countries ranked by percentage change between two years."""
    wide = compared(df, indicator, start, end)
    if wide.empty:
        return []
    change = ((wide[end] - wide[start]) / wide[start] * 100).sort_values(ascending=False)
    return [{"country": c, "change_percent": float(v), "start": float(wide.loc[c, start]), "end": float(wide.loc[c, end])}
            for c, v in change.head(top).items()]
