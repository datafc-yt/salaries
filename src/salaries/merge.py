"""Matching Understat player-seasons with SoFIFA wages (notebook "new").

There is no common identifier between the two sources. A player-season is
matched on four keys:

- the first letter of the name ("L" for "L. Messi" and "Lionel Messi");
- the rest of the name after the first space, lower case, without accents
  ("messi"); a single name ("Pedri") is used as is;
- the season (``year``, the year in which the season ends);
- the club, lower case, after renaming three Understat clubs.

Understat rows without a SoFIFA match are dropped. When a SoFIFA name appears
more than once in the same season after the join (homonyms, double matches),
all those rows are dropped (``keep=False``): ambiguous matches are excluded
rather than guessed. The study reports 5,149 player-seasons.
"""

import unicodedata

import pandas as pd

# Understat club name -> SoFIFA club name (lower case).
CLUB_RENAMES = {
    "rasenballsport leipzig": "rb leipzig",
    "barcelona": "fc barcelona",
    "paris saint germain": "paris saint-germain",
}


def strip_accents(s):
    return "".join(
        c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn"
    )


def remove_digits(names):
    """Some names carry a number (e.g. "18 L. Clayton"); it is removed."""
    return names.str.replace(r"\d+", "", regex=True).str.strip()


def add_join_keys(df, name_col, club_col):
    df["initial"] = df[name_col].str[0].str.lower()
    df["lastname"] = (
        df[name_col].str.split(" ", n=1).str[-1].str.lower().apply(strip_accents)
    )
    df["club"] = df[club_col].str.lower()
    return df


def merge_sources(players, wages):
    """Join Understat ``players`` and SoFIFA ``wages``; one row per player-season."""
    players = players.copy()
    wages = wages.copy()

    wages["Name"] = remove_digits(wages["Name"])
    players["player_name"] = remove_digits(players["player_name"])

    wages = add_join_keys(wages, "Name", "Club")
    players = add_join_keys(players, "player_name", "team_title")
    players["club"] = players["club"].replace(CLUB_RENAMES)

    merged = pd.merge(
        players, wages, how="left", on=["initial", "lastname", "year", "club"]
    )
    merged = merged.dropna(subset=["Wage"])
    merged = merged.drop_duplicates(subset=["Name", "year"], keep=False)
    return merged
