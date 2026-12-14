"""SoFIFA wages and ratings (original notebook: "Get Salaries").

Input: the ``FIFAxx_official_data.csv`` files of the Kaggle dataset
``bryanb/fifa-player-stats-database`` (see ``data/README.md``).
Output: one row per player and FIFA edition, with the weekly wage in euros
("Wage"), the club, the age and ten ratings.

Season convention: FIFA 17 is labelled ``year = 2017``. In the study, year 2017
is matched with the Understat season 2016-2017 (the year in which the season
ends).
"""

from pathlib import Path

import pandas as pd

# The ten SoFIFA columns kept by the original notebook (nine ratings + position).
TOP_SKILLS = [
    "Reactions",
    "Finishing",
    "StandingTackle",
    "Position",
    "BallControl",
    "SlidingTackle",
    "Interceptions",
    "HeadingAccuracy",
    "LongPassing",
    "Vision",
]

FILE_PATTERN = "FIFA*_official_data.csv"


def year_from_filename(path):
    """``FIFA17_official_data.csv`` -> 2017."""
    stem = Path(path).name.split("_")[0]  # "FIFA17"
    return int("20" + stem[-2:])


def read_fifa_file(path):
    df = pd.read_csv(path)
    df["year"] = year_from_filename(path)
    return df


def clean_wage(wage):
    """Convert a SoFIFA wage string such as ``"€525K"`` to a number (525000.0)."""
    if "\N{euro sign}" in wage:
        wage = wage.replace("\N{euro sign}", "")
    if "K" in wage:
        return float(wage.replace("K", "")) * 1000
    return float(wage)


def load_wages(raw_dir):
    """Rebuild the ``salaries.csv`` table of the original study.

    Steps (same order as the notebook): concatenate FIFA 17 to FIFA 23, keep
    name, wage, year, club, age and the ten columns of ``TOP_SKILLS``, drop
    incomplete rows, rename Bayern, convert wages to numbers, keep editions
    before FIFA 23 and wages above 1,000 euros per week.
    """
    files = sorted(Path(raw_dir).glob(FILE_PATTERN))
    if not files:
        raise FileNotFoundError(
            f"No {FILE_PATTERN} file in {raw_dir}. See data/README.md."
        )
    df = pd.concat((read_fifa_file(f) for f in files), ignore_index=True)

    df = df[["Name", "Wage", "year", "Club", "Age"] + TOP_SKILLS]
    df = df.dropna().copy()

    # Understat calls the club "Bayern Munich". The original notebook wrote the
    # SoFIFA name with a mis-decoded "u umlaut"; both spellings are covered.
    bayern = df["Club"].isin(["FC Bayern München", "FC Bayern M�nchen"])
    df.loc[bayern, "Club"] = "Bayern Munich"

    df["Wage"] = df["Wage"].apply(clean_wage)

    df = df[df["year"] < 2023]
    df = df[df["Wage"] > 1000]
    return df
