"""Out-of-sample error of the nine experiments (addition to the original study).

The original study, and results/metrics.csv, measure the error on the data the
models were fitted on (training RMSE). This script measures it on player-seasons
the model has not seen, with 5-fold cross-validation, in two ways:

- ``player_seasons``: the folds split the player-seasons at random
  (KFold, shuffled, seed 1). Another season of the same player may be in the
  training folds;
- ``players``: all the seasons of a player are in the same fold
  (GroupKFold on the Understat player id), so the model has never seen the
  player at all.

Published output: results/metrics_cv.csv (one row per model, feature set and
way of splitting: RMSE over all held-out predictions, mean and standard
deviation of the five fold RMSEs, and the training RMSE for comparison).

Usage (from the root of the repository, after run_experiments.py):

    python scripts/cross_validation.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.model_selection import GroupKFold, KFold  # noqa: E402

from salaries import models, pipeline  # noqa: E402
from salaries.paths import RESULTS  # noqa: E402

MODELS = ["random_forest", "catboost", "linear_regression"]
N_FOLDS = 5
SPLIT_SEED = 1


def splits(merged, scheme):
    index = np.arange(len(merged))
    if scheme == "player_seasons":
        return list(KFold(n_splits=N_FOLDS, shuffle=True, random_state=SPLIT_SEED).split(index))
    if scheme == "players":
        return list(GroupKFold(n_splits=N_FOLDS).split(index, groups=merged["id"].to_numpy()))
    raise ValueError(scheme)


def main():
    merged = pipeline.load_merged().reset_index(drop=True)
    train = pd.read_csv(RESULTS / "metrics.csv").set_index(["model", "feature_set"])
    rows = []
    for scheme in ["player_seasons", "players"]:
        folds = splits(merged, scheme)
        for model_name in MODELS:
            for feature_set in models.FEATURE_SETS:
                total, per_fold = models.cross_validated_rmse(model_name, merged, feature_set, folds)
                rows.append({
                    "model": model_name,
                    "feature_set": feature_set,
                    "folds": f"{N_FOLDS}-fold, split by {scheme.replace('_', '-')}",
                    "rmse_cv_eur_per_week": round(total, 3),
                    "rmse_cv_fold_mean": round(float(np.mean(per_fold)), 3),
                    "rmse_cv_fold_std": round(float(np.std(per_fold)), 3),
                    "rmse_train_eur_per_week": train.loc[(model_name, feature_set), "rmse_train_eur_per_week"],
                })
                print(f"{scheme:15s} {model_name:18s} {feature_set:10s} "
                      f"RMSE (cross-validated) = {total:,.0f} EUR/week")
    pd.DataFrame(rows).to_csv(RESULTS / "metrics_cv.csv", index=False)
    print(f"Written {RESULTS / 'metrics_cv.csv'}")


if __name__ == "__main__":
    main()
