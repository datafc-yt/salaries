"""How much do the results depend on the seed of the Random Forest?

The study uses ``random_state=1``. This script refits the Random Forest with
seeds 0 to 19 and writes:

- results/rmse_by_seed.csv: training RMSE of each feature set for each seed;
- results/ranking_stability.csv: for every player-season that enters a top 10
  (Understat model) with at least one seed, the number of seeds for which it is
  in the top 10, its rank with seed 1 and its median rank, for the reference
  rankings (outfield players only, as in the paper) and for the variant of the
  original notebook (all player-seasons).

Usage (from the root of the repository):

    python scripts/ranking_stability.py [--seeds 20]
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from salaries import models, pipeline, rankings  # noqa: E402
from salaries.paths import RESULTS  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seeds", type=int, default=20, help="number of seeds (0 to n-1)")
    args = parser.parse_args()
    seeds = range(args.seeds)

    merged = pipeline.load_merged()
    rmse_rows, rank_rows = [], []
    for seed in seeds:
        for feature_set in models.FEATURE_SETS:
            _, X, y, pred = models.fit_predict("random_forest", merged, feature_set, random_state=seed)
            rmse_rows.append({"seed": seed, "feature_set": feature_set,
                              "rmse_train_eur_per_week": round(models.rmse(y, pred), 3)})
            if feature_set == "understat":
                gaps = rankings.add_gaps(merged, pred)
                versions = {"outfield players (reference)": rankings.outfield_only(gaps),
                            "all player-seasons (notebook)": gaps}
                for version, data in versions.items():
                    for name, top in [("overpaid", rankings.overpaid(data)),
                                      ("underpaid", rankings.underpaid(data))]:
                        for rank, row in enumerate(top.itertuples(), start=1):
                            rank_rows.append({"version": version, "ranking": name, "seed": seed,
                                              "rank": rank, "player": row.player_name,
                                              "club": row.team_title, "season": row.season})
        print(f"seed {seed} done")

    rmse = pd.DataFrame(rmse_rows)
    rmse.to_csv(RESULTS / "rmse_by_seed.csv", index=False)
    print(rmse.groupby("feature_set")["rmse_train_eur_per_week"].describe().round(0))

    ranks = pd.DataFrame(rank_rows)
    keys = ["version", "ranking", "player", "club", "season"]
    stability = ranks.groupby(keys).agg(
        seeds_in_top10=("seed", "nunique"), median_rank=("rank", "median")).reset_index()
    seed1 = ranks[ranks["seed"] == models.RANDOM_STATE][keys + ["rank"]].rename(
        columns={"rank": "rank_seed_1"})
    stability = stability.merge(seed1, on=keys, how="left")
    stability["seeds_tested"] = len(seeds)
    stability = stability.sort_values(["version", "ranking", "rank_seed_1", "median_rank"],
                                      ascending=[False, True, True, True])
    stability.to_csv(RESULTS / "ranking_stability.csv", index=False)
    print(stability.to_string(index=False))


if __name__ == "__main__":
    main()
