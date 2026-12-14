"""Get and check the SoFIFA files used by the study.

Source: Kaggle dataset bryanb/fifa-player-stats-database ("FIFA23 OFFICIAL
DATASET", B. Boule), version 35 of 25 October 2022, files
``FIFA17_official_data.csv`` to ``FIFA23_official_data.csv``. The data were
scraped from sofifa.com by the author of the dataset.

The files are NOT copied into this repository. Two ways to get them:

1. by hand: download the dataset from
   https://www.kaggle.com/datasets/bryanb/fifa-player-stats-database
   and put the seven ``FIFAxx_official_data.csv`` files in ``data/raw/sofifa/``;
2. with the official Kaggle command-line tool and YOUR OWN Kaggle account
   (``pip install kaggle``, API token in ``~/.kaggle/kaggle.json``, which must
   never be committed):

       python scripts/get_sofifa.py --kaggle

Then this script checks the files against the checksums of the version used.

Usage (from the root of the repository):

    python scripts/get_sofifa.py            # check only
    python scripts/get_sofifa.py --kaggle   # download with the Kaggle CLI, then check
"""

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from salaries.paths import RAW_SOFIFA  # noqa: E402

DATASET = "bryanb/fifa-player-stats-database"

# SHA-256 of the files of version 35 (25 October 2022), the version of the study.
CHECKSUMS = {
    "FIFA17_official_data.csv": "e0ff3bffcfec517c2428cd0b7fcb9269c79b25e08b6877b9b3d907e55751c789",
    "FIFA18_official_data.csv": "19e989b25af792979f721927ef4a14dee2e96a125edb7673197d88e1414f7b2e",
    "FIFA19_official_data.csv": "f0d8919add0cc594f50c6b2b93cdd8792c10c252a89b34cee96a4f3a7a7b9d2e",
    "FIFA20_official_data.csv": "3d3410a8823762ab0eeb6af1f08731427e54f108829101635c78bde743bc67af",
    "FIFA21_official_data.csv": "7c08ee7658a10cb2bc9a08415a60e4b6fc370d06f272b071e1f7a97bfadbb211",
    "FIFA22_official_data.csv": "1563532239a0f89e3803eb7543240927b6b1e54d320e91f858e254572083a2c9",
    "FIFA23_official_data.csv": "e3204982c823e1626528386eede38916040e29121095d96feee454addf1cdf40",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def download_with_kaggle_cli(out):
    if shutil.which("kaggle") is None:
        sys.exit("The Kaggle CLI is not installed (pip install kaggle). See data/README.md.")
    out.mkdir(parents=True, exist_ok=True)
    for name in CHECKSUMS:
        subprocess.run(
            ["kaggle", "datasets", "download", "-d", DATASET, "-f", name, "-p", str(out)],
            check=True,
        )
        # The CLI may save a file as <name>.zip: unzip it in place.
        zipped = out / f"{name}.zip"
        if zipped.exists():
            shutil.unpack_archive(str(zipped), str(out))
            zipped.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=RAW_SOFIFA,
                        help="folder of the FIFA files (default: data/raw/sofifa)")
    parser.add_argument("--kaggle", action="store_true",
                        help="download with the Kaggle CLI (your own Kaggle account)")
    args = parser.parse_args()

    if args.kaggle:
        download_with_kaggle_cli(args.out)

    missing, different = [], []
    for name, expected in CHECKSUMS.items():
        path = args.out / name
        if not path.exists():
            missing.append(name)
        elif sha256(path) != expected:
            different.append(name)

    if missing:
        print(f"Missing in {args.out}:")
        for name in missing:
            print("  ", name)
        print("See data/README.md to get them.")
        sys.exit(1)
    if different:
        print("These files differ from the version used in the study (Kaggle version 35):")
        for name in different:
            print("  ", name)
        print("The pipeline will run, but the results may differ from the paper.")
        sys.exit(2)
    print(f"SoFIFA files ready in {args.out} (identical to Kaggle version 35).")


if __name__ == "__main__":
    main()
