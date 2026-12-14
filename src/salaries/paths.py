"""Where the data and the results live, relative to the root of the repository.

Nothing here points outside the repository: raw files are expected in
``data/raw/`` (ignored by git), intermediate tables go to ``data/processed/``
(ignored by git) and the published results go to ``results/``.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DATA = ROOT / "data"
RAW = DATA / "raw"
RAW_UNDERSTAT = RAW / "understat"
RAW_SOFIFA = RAW / "sofifa"
PROCESSED = DATA / "processed"

RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"
# Player-level tables (they contain SoFIFA wages): written locally, never committed.
RESULTS_PLAYERS = RESULTS / "players"
