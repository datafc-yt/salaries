# Data

**No data file is stored in this repository.** Everything in `data/` except
this README is ignored by git. The scripts below download or check the files
and rebuild the intermediate tables locally.

Expected layout after the two steps:

```
data/
  raw/
    understat/<league>/players_<league>_<yy-yy>.csv   (5 leagues x 6 seasons)
    sofifa/FIFA17_official_data.csv ... FIFA23_official_data.csv
  processed/
    salaries.csv   (built by scripts/prepare_data.py)
    merged.csv     (built by scripts/prepare_data.py)
```

## 1. Understat season statistics

| | |
|---|---|
| What | One row per player, club and season: games, minutes, goals, xG, assists, xA, shots, key passes, cards, non-penalty goals and xG, xGChain, xGBuildup, position, team |
| Source | [understat.com](https://understat.com), collected by D. Carrion in the GitHub repository [douglasbc/scraping-understat-dataset](https://github.com/douglasbc/scraping-understat-dataset), folder `datasets/` |
| Version used | commit [`87960c2`](https://github.com/douglasbc/scraping-understat-dataset/tree/87960c218d873b63daabdd851e93adbecab77faa) "Updated 12/12 matches" (13 December 2021), the last commit of the repository |
| Files used | `players_<league>_<season>.csv` for `bundesliga`, `epl`, `la_liga`, `ligue_1`, `serie_a`, seasons `16-17` to `21-22` |
| Licence | **none** (checked on 13 December 2026: the repository has no licence file and GitHub reports no licence). The files are therefore not redistributed here, and the scraping code of that repository is not reused. |
| How to get them | `python scripts/download_understat.py` downloads the 30 files from GitHub at the frozen commit and checks their SHA-256 checksums |

**Important: the 2021-2022 season is incomplete.** The source repository was
last updated on 12 December 2021, so the files labelled `21-22` only cover
the matches played until then: at most 15 to 18 games per player depending on
the league, out of 34 or 38 (less than half of the season). The study uses
them as they are; the 2021-2022 player-seasons of the study (`year = 2022`)
are therefore based on less than half a season of statistics, while their
wages are full-season wages.

## 2. SoFIFA wages and ratings

| | |
|---|---|
| What | One row per player and FIFA edition: name, age, club, weekly wage in euros ("Wage"), ratings (Reactions, Vision, Finishing...) and position |
| Source | [sofifa.com](https://sofifa.com) (ratings of the EA Sports FIFA video games), scraped by B. Boule in the Kaggle dataset [bryanb/fifa-player-stats-database](https://www.kaggle.com/datasets/bryanb/fifa-player-stats-database) ("FIFA23 OFFICIAL DATASET") |
| Version used | version 35, last updated 25 October 2022 |
| Files used | `FIFA17_official_data.csv` to `FIFA23_official_data.csv` (FIFA 23 is read and then left out, as in the original code) |
| Licence | the Kaggle page labels the dataset "CC0: Public Domain" (read through the Kaggle API on 13 December 2026). The data themselves come from sofifa.com and EA Sports: this repository does not redistribute them, and does not publish player-level tables containing the wages. |
| How to get them | download the dataset from Kaggle with your own account (by hand, or `python scripts/get_sofifa.py --kaggle` with the official Kaggle CLI and your own API token, which must never be committed), put the seven files in `data/raw/sofifa/`, then run `python scripts/get_sofifa.py` to check their SHA-256 checksums |

The wage is the **video game** wage published by SoFIFA, in euros per week, not
an official salary.

### Season convention

FIFA 17 is labelled `year = 2017` and matched with the Understat season
2016-2017: `year` is always the year in which the season ends.

## 3. Intermediate tables (built locally)

`python scripts/prepare_data.py` writes:

- `data/processed/salaries.csv`: SoFIFA wages and ratings, FIFA 17 to FIFA 22,
  wages above 1,000 euros per week (80,940 rows);
- `data/processed/merged.csv`: Understat player-seasons matched with a SoFIFA
  wage on initial, last name, club and season (5,149 rows).

With the versions above, `salaries.csv` is identical to the file used in the
study.
