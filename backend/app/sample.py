"""Invented indicator values for fictional countries, so the app runs offline."""
from pathlib import Path

import numpy as np
import pandas as pd


def make_sample(path: Path, countries: int = 12, seed: int = 0) -> None:
    rng = np.random.default_rng(seed)
    years = np.arange(2000, 2023)
    rows = []
    for i in range(countries):
        name, iso = f"Country {chr(65 + i)}", f"C{chr(65 + i)}{chr(65 + i)}"
        gdp = rng.uniform(800, 30_000) * np.cumprod(1 + rng.normal(rng.uniform(0.01, 0.06), 0.03, len(years)))
        life = np.clip(48 + 7.5 * np.log10(gdp) - 14 + np.linspace(0, rng.uniform(1, 5), len(years)), 45, 86)
        energy = 90 * gdp ** 0.42 * rng.uniform(0.7, 1.3)
        for y, g, l, e in zip(years, gdp, life, energy):
            rows += [(name, iso, y, "gdp_per_capita", round(g, 1)), (name, iso, y, "life_expectancy", round(l, 2)),
                     (name, iso, y, "energy_use", round(e, 1))]
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows, columns=["country", "iso3", "year", "indicator", "value"]).to_csv(path, index=False)
