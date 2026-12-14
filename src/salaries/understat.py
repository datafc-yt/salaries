"""Understat season statistics (original notebook: "new", first cells).

Input: the ``players_<league>_<yy-yy>.csv`` files of the GitHub repository
``douglasbc/scraping-understat-dataset`` (see ``data/README.md``), one file per
league and season, one row per player and club.

Only the five major leagues are used (the Russian league is left out).
"""

from pathlib import Path

import pandas as pd

# Folder names of the source repository, in the order used by the notebook.
LEAGUES = ["bundesliga", "epl", "la_liga", "ligue_1", "serie_a"]

# The notebook derived the league from the file name ("..._la_liga_16-17.csv"
# gives "liga") and then renamed two of them. Kept as is: these labels become
# column names of the model.
LEAGUE_RENAMES = {"a": "serie a", "1": "ligue 1"}

FIRST_YEAR = 2017  # season 2016-2017


def season_end_year(path):
    """``players_epl_16-17.csv`` -> 2017 (the year in which the season ends)."""
    return int("20" + Path(path).name.split(".")[0][-2:])


def league_from_filename(path):
    """``players_la_liga_16-17.csv`` -> ``"liga"`` (as in the notebook)."""
    return Path(path).name.split("_")[-2]


def read_season_file(path):
    df = pd.read_csv(path)
    df["year"] = season_end_year(path)
    df["league"] = league_from_filename(path)
    return df


def season_files(raw_dir):
    raw_dir = Path(raw_dir)
    files = []
    for league in LEAGUES:
        files += sorted((raw_dir / league).glob("players*"))
    if not files:
        raise FileNotFoundError(
            f"No Understat players file in {raw_dir}. "
            "Run scripts/download_understat.py (see data/README.md)."
        )
    return files


def load_players(raw_dir):
    """All player-seasons of the five leagues, from 2016-2017 onwards."""
    df = pd.concat((read_season_file(f) for f in season_files(raw_dir)), ignore_index=True)
    df["league"] = df["league"].replace(LEAGUE_RENAMES)
    df = df[df["year"] >= FIRST_YEAR].copy()
    return df
