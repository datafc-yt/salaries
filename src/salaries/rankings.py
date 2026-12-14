"""Overpaid and underpaid player-seasons (notebook "new", end of the "Model" section).

The gap of a player-season is ``SoFIFA wage - predicted wage`` (euros per
week), where the prediction comes from the Random Forest fitted on Understat
statistics only. A positive gap means "paid more than the statistics justify"
(overpaid), a negative gap "paid less" (underpaid).

Rankings are made season by season: the same player can appear several times.
As in the notebook, predictions are made on the player-seasons used to fit the
model (in-sample).
"""

import pandas as pd

COLUMNS = [
    "player_name", "team_title", "league", "year", "position", "Age", "games", "time",
    "xGChain", "xGBuildup", "Wage", "predicted_wage", "gap", "relative_gap",
]


def add_gaps(merged, predictions):
    out = merged.copy()
    out["predicted_wage"] = predictions
    out["gap"] = out["Wage"] - out["predicted_wage"]
    # Relative gap, as in the notebook ("percent_diff"): gap / wage, rounded.
    out["relative_gap"] = round(out["gap"] / out["Wage"], 2)
    out["season"] = (out["year"] - 1).astype(str) + "-" + out["year"].astype(str)
    return out


def outfield_only(gaps):
    """Leave out goalkeepers (Understat position "GK" or "GK S").

    Not in the original notebook. The tables of the paper (Tables 2 and 3) are
    reproduced exactly with this filter: the only goalkeeper of the notebook's
    top 10 (Marc-Andre ter Stegen, 2021-2022, 10th overpaid) is not in the
    paper's table, which lists the 11th player-season instead. Understat
    statistics say little about goalkeeping, which would justify the filter.
    """
    return gaps[~gaps["position"].str.contains("GK")]


def overpaid(gaps, n=10):
    return gaps.sort_values("gap", ascending=False).head(n)[["season"] + COLUMNS]


def underpaid(gaps, n=10):
    return gaps.sort_values("gap", ascending=True).head(n)[["season"] + COLUMNS]


def by_player(gaps, top):
    """Sum of the gaps of each player over his seasons in a ranking."""
    return (
        top.groupby("player_name")["gap"]
        .agg(["count", "sum"])
        .sort_values("sum", key=abs, ascending=False)
    )


def clubs(top):
    """Number of seasons of each club in a ranking."""
    return top["team_title"].value_counts()


def mean_age(top):
    """Mean of the SoFIFA "Age" field.

    In these files the field looks like the age just before the season starts
    (e.g. Bale: 26 in FIFA 17, season 2016-2017; he turned 27 in July 2016), so
    it is about one year lower than the age at the end of the season.
    """
    return top["Age"].mean()
