"""Build the two intermediate tables of the study (written to data/processed/).

- ``salaries.csv``: SoFIFA wages and ratings, FIFA 17 to FIFA 22
  (80,940 rows with the data of the study);
- ``merged.csv``: Understat player-seasons matched with a SoFIFA wage
  (5,149 rows with the data of the study).

Both files contain third-party data: they stay in data/ (ignored by git).

Usage (from the root of the repository):

    python scripts/prepare_data.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from salaries import pipeline  # noqa: E402

if __name__ == "__main__":
    pipeline.build()
