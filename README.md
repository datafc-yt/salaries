# Evaluating football players' salaries based on advanced game statistics

Code of the study by Yvenn Amara-Ouali (Data FC), presented at the 54es Journées
de Statistique de la SFdS (Brussels, 2023), and used in the Data FC video on
overpaid and underpaid players.

- Paper: Amara-Ouali Y. (2023), « Evaluating football players' salaries based on
  advanced game statistics », 54es Journées de Statistique de la SFdS, Bruxelles.
  [PDF](https://drive.google.com/file/d/1Nyw_8GynooyzJcE3Be9jvlqCpNoEbAOJ/view)
- Video (Data FC, in French): **[VIDEO LINK: to be added when the video is published]**

> **Note.** The video presents a more recent, adapted version of this work.
> Some figures and rankings shown in the video differ from the paper. This
> repository reproduces the paper.

---

## Résumé en français

**La question.** Un modèle qui ne voit que les statistiques avancées d'un joueur
sur une saison (xG, xA, xGChain, xGBuildup…) peut-il expliquer son salaire ? Et
qui, saison par saison, a été payé bien plus, ou bien moins, que ce que ses
statistiques justifiaient ?

**Les données.** Les statistiques de saison d'[Understat](https://understat.com)
(cinq grands championnats, saisons 2016-2017 à 2021-2022), via le dépôt GitHub
`douglasbc/scraping-understat-dataset`, et les salaires et notes du jeu FIFA
publiés par [SoFIFA](https://sofifa.com) (champ « Wage », en euros par semaine),
via le jeu Kaggle `bryanb/fifa-player-stats-database`. Les deux sources sont
croisées sur l'initiale, le nom, le club et la saison : 5 149 saisons de
joueurs. **Aucune donnée n'est stockée dans ce dépôt** : les scripts les
téléchargent ou les vérifient (voir `data/README.md`).

**Le modèle.** Une forêt aléatoire (Random Forest de scikit-learn, réglages par
défaut, graine 1), comparée à CatBoost et à une régression linéaire, sur trois
jeux de variables : Understat seul, notes SoFIFA seules, les deux. L'écart d'une
saison de joueur est « salaire SoFIFA − salaire prévu par le modèle Understat ».

**Les résultats du papier sont reproduits** : même nombre de saisons de joueurs
(5 149), même erreur pour le modèle Understat (RMSE de 14 004 € par semaine),
mêmes variables en tête (xGChain et xGBuildup ; « Reactions » côté SoFIFA),
mêmes deux top 10, à l'euro près (chez les surpayés, une fois écarté le seul
gardien du classement, comme dans le papier). Comme dans le papier, ces erreurs
sont mesurées sur les données d'entraînement. Les erreurs des modèles SoFIFA (7 888) et
combiné (8 331) dépendent de la graine du Random Forest : on obtient 7 750 et
8 264 avec la graine 1, et de 7 723 à 7 947 (SoFIFA) et de 8 215 à 8 491 (les
deux) avec les graines 0 à 19. Le haut des deux classements est stable d'une
graine à l'autre, leur seconde moitié beaucoup moins. Classement de référence :
sans les gardiens, comme dans le papier et la vidéo.

**Ajout à l'étude : l'erreur sur des joueurs non vus.** Mesurée par validation
croisée à 5 plis (`results/metrics_cv.csv`), l'erreur du Random Forest Understat
passe de 14 004 € (données d'entraînement) à environ 38 000 € par semaine
(37 729 en séparant les saisons de joueurs, 39 009 en séparant les joueurs) ;
SoFIFA : 22 371 et 28 081 ; les deux : 23 116 et 27 925. Les notes SoFIFA restent
nettement meilleures que les statistiques Understat. Hors échantillon, CatBoost
fait aussi bien ou mieux que le Random Forest, et combiner les deux sources
n'apporte rien ou presque. Détails ci-dessous (en anglais).

**Reproduire.** Python 3.9, puis :

```
python -m venv .venv
.venv\Scripts\activate            (Windows)   |   source .venv/bin/activate   (macOS, Linux)
pip install -r requirements.txt
python scripts/run_all.py         (après avoir téléchargé les fichiers SoFIFA, voir data/README.md)
```

---

## What the code does

1. **SoFIFA wages** (`src/salaries/sofifa.py`): reads FIFA 17 to FIFA 23, keeps
   name, weekly wage, club, age and ten columns (nine ratings and the position),
   drops incomplete rows, keeps FIFA 17 to FIFA 22 and wages above 1,000 euros
   per week (80,940 rows).
2. **Understat statistics** (`src/salaries/understat.py`): reads the player files
   of the Bundesliga, Premier League, La Liga, Ligue 1 and Serie A, seasons
   2016-2017 to 2021-2022 (15,703 player-seasons).
3. **Matching** (`src/salaries/merge.py`): joins both sources on the first
   letter of the name, the rest of the name (lower case, no accents), the club
   and the season; unmatched rows and ambiguous matches are dropped
   (5,149 player-seasons).
4. **Models** (`src/salaries/models.py`): Random Forest, CatBoost and linear
   regression on three feature sets, each completed with one-hot columns for the
   Understat position, the league and the season:
   - Understat (14): games, time, goals, xG, assists, xA, shots, key passes,
     yellow cards, red cards, npg, npxG, xGChain, xGBuildup;
   - SoFIFA (9): Reactions, Finishing, StandingTackle, BallControl,
     SlidingTackle, Interceptions, HeadingAccuracy, LongPassing, Vision;
   - both (23).
5. **Rankings** (`src/salaries/rankings.py`): gap = SoFIFA wage − wage predicted
   by the Random Forest on Understat statistics, season by season; reference
   rankings without goalkeepers, as in the paper.
6. **Out-of-sample error** (`scripts/cross_validation.py`, addition to the
   study): 5-fold cross-validation of the nine experiments.

Season convention: `year = 2017` is the 2016-2017 season (FIFA 17).

## Results

All the files below are produced by `scripts/run_experiments.py`,
`scripts/ranking_stability.py` and `scripts/cross_validation.py`.

### Error of the nine experiments (`results/metrics.csv`)

RMSE in euros per week, **measured on the training data** (each model is fitted
on all 5,149 player-seasons and evaluated on the same rows, as in the original
study).

| Model | Understat | SoFIFA | Both |
|---|---:|---:|---:|
| Random Forest (seed 1) | 14,004 | 7,750 | 8,264 |
| CatBoost (default, seed 0) | 25,584 | 12,884 | 11,411 |
| Linear regression | 42,153 | 39,688 | 34,907 |
| *Paper (Random Forest)* | *14,004* | *7,888* | *8,331* |

The Understat value of the paper is reproduced exactly. The SoFIFA and combined
values depend on the seed of the Random Forest (`results/rmse_by_seed.csv`,
seeds 0 to 19: 7,723 to 7,947 and 8,215 to 8,491): the paper's values are
within this range, but they were not obtained with seed 1 and could not be
matched exactly (no seed from 0 to 300 gives either of them once rounded). The
conclusions do not change: the SoFIFA ratings give a lower error than the
Understat statistics, and adding the Understat statistics to the ratings does
not improve it; the Random Forest has the lowest error of the three models.

### Error on unseen player-seasons (`results/metrics_cv.csv`, addition)

Not in the original study. 5-fold cross-validation (`scripts/cross_validation.py`):
each model is fitted on four folds and evaluated on the fifth. Two ways of
splitting: by player-season (shuffled, seed 1: another season of the same
player may be in the training folds) and by player (all the seasons of a player
in the same fold: the player is entirely unseen). RMSE in euros per week over
all held-out predictions, training RMSE in brackets.

| Model | Split | Understat | SoFIFA | Both |
|---|---|---:|---:|---:|
| Random Forest (seed 1) | player-seasons | 37,729 (14,004) | 22,371 (7,750) | 23,116 (8,264) |
| Random Forest (seed 1) | players | 39,009 | 28,081 | 27,925 |
| CatBoost (default, seed 0) | player-seasons | 37,086 (25,584) | 20,264 (12,884) | 20,370 (11,411) |
| CatBoost (default, seed 0) | players | 38,988 | 25,902 | 25,020 |
| Linear regression | player-seasons | 42,691 (42,153) | 40,029 (39,688) | 35,447 (34,907) |
| Linear regression | players | 43,418 | 40,507 | 36,256 |

Reading: the error on unseen data is about 2.7 times the training error for the
Random Forest (it fits its training data very closely). The SoFIFA ratings stay
much better predictors of the SoFIFA wage than the Understat statistics. Two
conclusions of the study are only true of the training error: out of sample,
CatBoost does as well as or better than the Random Forest, and the combined
feature set is about as good as the SoFIFA ratings alone (slightly worse when
splitting by player-season, slightly better when splitting by player).

### Feature importances (`results/importances_*.csv`, `results/figures/`)

- Understat model: **xGChain** (0.30) and **xGBuildup** (0.13) come first,
  followed by the La Liga indicator (0.10). The position columns weigh little.
- SoFIFA and combined models: **Reactions** dominates (about 0.65).

### Overpaid and underpaid player-seasons (`results/top10.md`)

Both top 10 of the paper (Tables 2 and 3) are reproduced to the euro.

**Reference rankings: outfield players only.** Goalkeepers are left out, as in
the paper and in the video: Understat statistics say little about goalkeeping.
**Variant: the original notebook**, which ranks all player-seasons; its overpaid
top 10 includes one goalkeeper (Marc-André ter Stegen, 2021-2022, 10th) in
place of Toni Kroos 2020-2021 (11th); its underpaid top 10 is the same. Both
versions are in `results/top10.md`, the reference first.

**Stability across seeds** (`results/ranking_stability.csv`, seeds 0 to 19,
reference rankings; the file also gives the notebook variant). The head of
each ranking is robust, the second half is not:

- overpaid: Hazard 2019-2020 and 2020-2021 (20 seeds out of 20), Ronaldo
  2018-2019 (19), Hazard 2017-2018 (18), Higuaín (14), Bale 2016-2017 (13),
  Messi 2021-2022 (12), Lewandowski (9), Kroos 2018-2019 (6), Kroos 2020-2021
  (2); De Bruyne 2021-2022 (14) and 2018-2019 (12) and Bale 2018-2019 (10)
  often enter;
- underpaid: Pedri, Fabián Ruiz and Merino (20 out of 20), Isak (19),
  André Silva (16), then Mount (9), Guevara (7), Saka (4), Mandi (3),
  Paulinho (2); Dzeko 2016-2017 (11), Merino 2019-2020 (10) and Haaland
  2020-2021 (9) often enter.

The published rankings are those of seed 1, the seed of the original notebook.

### Not published

Player-level tables (they contain SoFIFA wages) are written to
`results/players/`, which is ignored by git. `results/top10.md` only gives the
gap, not the wages.

## How to reproduce, step by step

Requirements: Python 3.9 (the study ran on Python 3.9.7 with Anaconda). The
pinned versions of `requirements.txt` are those of Anaconda 2021.11, the likely
original environment; the results were also checked with Python 3.12,
pandas 3.1 and scikit-learn 1.10 (identical Random Forest results).

```bash
git clone https://github.com/datafc-yt/salaries.git
cd salaries
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
```

1. **Understat**: `python scripts/download_understat.py` (downloads 30 files
   from GitHub at a frozen commit and checks them).
2. **SoFIFA**: download the Kaggle dataset `bryanb/fifa-player-stats-database`
   with your own Kaggle account and put the seven `FIFAxx_official_data.csv`
   files in `data/raw/sofifa/`, then `python scripts/get_sofifa.py` to check
   them (or `python scripts/get_sofifa.py --kaggle` with the Kaggle CLI).
3. **Everything else**: `python scripts/run_all.py`, or step by step:

   ```bash
   python scripts/prepare_data.py       # data/processed/salaries.csv and merged.csv
   python scripts/run_experiments.py    # results/ (a few minutes, CatBoost is the slowest)
   python scripts/ranking_stability.py  # results/rmse_by_seed.csv, ranking_stability.csv
   python scripts/cross_validation.py   # results/metrics_cv.csv (about 25 minutes, CatBoost)
   ```

4. **Notebooks** (optional, to explore): `notebooks/01_data.ipynb`,
   `02_models.ipynb`, `03_rankings.ipynb`.
5. **Tests** (fabricated sample, no download needed): `pytest`.

## Repository structure

```
README.md            this file
LICENSE              MIT (code only)
requirements.txt     pinned versions
pyproject.toml       package metadata (src/salaries)
data/README.md       where the data come from and how to get them (no data stored)
scripts/             download, checks, preparation, experiments, stability, cross-validation, run_all
src/salaries/        reusable functions (loading, matching, models, rankings)
notebooks/           short notebooks telling the analysis (executed; tables show gaps, no wages)
results/             metrics, importances, figures, top 10 (no raw data)
tests/               quick tests on a fabricated sample
```

## Differences from the original research code

The research notebooks were rewritten as modules and scripts **without changing
the analysis**: same data, same matching, same features, same model and
hyperparameters, same seed. The reproduced numbers above show it. Details:

- Paths are relative to the repository; the files are read in sorted order (the
  order matters for the Random Forest and is the one of the original run).
- Assignments that relied on pandas "chained assignment"
  (`df['club'][mask] = ...`) are written with `.loc`, with the same effect.
- The Bayern Munich renaming covers the correct spelling of the SoFIFA club
  name as well as the mis-decoded one written in the notebook.
- The notebook also printed a MAPE. Its formula was incorrect and it is not used
  in the paper: it is not reproduced.
- Three columns computed in the notebook but used by no model (`diff_xG`,
  `diff_xA`, `diff_npxG`) are not computed.
- CatBoost: the notebook's CatBoost cell did not run as saved. It is
  reconstructed with CatBoost's default settings and the position, league and
  season as categorical features. Linear regression uses the same one-hot
  columns as the Random Forest.
- The outfield-only version of the rankings, used as the reference, is an
  addition to the notebook (see above); it gives the tables of the paper.
- The out-of-sample error (`scripts/cross_validation.py`,
  `results/metrics_cv.csv`) is an addition: the original study only reports
  the training error.

## Limitations

- **Training error.** The RMSE is computed on the data used to fit the models.
  For a Random Forest, this error is much lower than the error on unseen
  player-seasons (about 38,000 instead of 14,004 euros per week for the
  Understat model, see `results/metrics_cv.csv`); it compares models on how
  well they fit, not on how well they predict.
- **Gaps on the training data.** The gaps of the rankings are also measured on
  player-seasons the model has seen.
- **Incomplete 2021-2022 season.** The Understat files stop on 12 December 2021:
  the 2021-2022 player-seasons are based on less than half a season (see
  `data/README.md`). This concerns, for instance, Lionel Messi's 2021-2022
  season in the overpaid top 10 (10 games, 779 minutes).
- **Game wages.** "Wage" is the weekly wage of the FIFA video game published by
  SoFIFA, not an official salary.
- **Name matching.** Players are matched on initial, name, club and season; some
  players are missed and ambiguous matches are dropped.
- **Seed.** The Random Forest is random; the published results use seed 1, the
  seed of the original notebook.

## Citation

> Amara-Ouali Y. (2023). Evaluating football players' salaries based on advanced
> game statistics. 54es Journées de Statistique de la SFdS, Bruxelles.

## Licence

Code: MIT (see `LICENSE`). The data are not part of this repository and remain
under the terms of their sources (see `data/README.md`).
