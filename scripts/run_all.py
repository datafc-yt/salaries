"""Run the whole pipeline, from the raw data to the results.

1. download the Understat files (GitHub, frozen commit) and check them;
2. check the SoFIFA files (to be downloaded from Kaggle first, see data/README.md);
3. build data/processed/salaries.csv and merged.csv;
4. run the nine experiments and write results/;
5. refit the Random Forest with 20 seeds to measure the stability of the results;
6. measure the out-of-sample error of the nine experiments (5-fold cross-validation).

Usage (from the root of the repository):

    python scripts/run_all.py
"""

import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent

STEPS = [
    "download_understat.py",
    "get_sofifa.py",
    "prepare_data.py",
    "run_experiments.py",
    "ranking_stability.py",
    "cross_validation.py",
]


def main():
    for step in STEPS:
        print(f"\n=== {step} ===", flush=True)
        result = subprocess.run([sys.executable, str(SCRIPTS / step)])
        if result.returncode != 0:
            sys.exit(f"Step {step} failed (exit code {result.returncode}).")
    print("\nDone. See results/ (published) and results/players/ (local only).")


if __name__ == "__main__":
    main()
