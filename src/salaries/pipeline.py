"""Build and load the intermediate tables (data/processed/, ignored by git)."""

import pandas as pd

from salaries import merge, sofifa, understat
from salaries.paths import PROCESSED, RAW_SOFIFA, RAW_UNDERSTAT


def build(verbose=True):
    """Write ``salaries.csv`` and ``merged.csv`` in data/processed/ and return them.

    The original notebooks went through ``salaries.csv``: the table is read back
    from that file so that the next steps see exactly the same values and types.
    """
    PROCESSED.mkdir(parents=True, exist_ok=True)

    wages = sofifa.load_wages(RAW_SOFIFA)
    wages.to_csv(PROCESSED / "salaries.csv", index=False)
    wages = pd.read_csv(PROCESSED / "salaries.csv")

    players = understat.load_players(RAW_UNDERSTAT)
    merged = merge.merge_sources(players, wages)
    merged.to_csv(PROCESSED / "merged.csv", index=False)

    if verbose:
        print(f"salaries.csv: {len(wages):,} SoFIFA player-editions (FIFA 17 to FIFA 22)")
        print(f"Understat: {len(players):,} player-seasons (five leagues, 2016-2017 to 2021-2022)")
        print(f"merged.csv: {len(merged):,} player-seasons matched with a SoFIFA wage")
    return wages, merged


def load_merged():
    """Read data/processed/merged.csv (built first if needed)."""
    path = PROCESSED / "merged.csv"
    if not path.exists():
        build()
    return pd.read_csv(path)
