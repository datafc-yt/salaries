"""Download the Understat player files used by the study.

Source: GitHub repository douglasbc/scraping-understat-dataset (D. Carrion),
folder ``datasets/``, frozen at commit 87960c2 ("Updated 12/12 matches",
13 December 2021), which is the version used by the study.

The repository has no licence: its files are NOT copied into this repository.
This script downloads them from GitHub into ``data/raw/understat/`` (ignored
by git) and checks them against the checksums of the version used.

Usage (from the root of the repository):

    python scripts/download_understat.py
"""

import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from salaries.paths import RAW_UNDERSTAT  # noqa: E402

REPO = "douglasbc/scraping-understat-dataset"
COMMIT = "87960c218d873b63daabdd851e93adbecab77faa"
BASE_URL = f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/datasets"

LEAGUES = ["bundesliga", "epl", "la_liga", "ligue_1", "serie_a"]
SEASONS = ["16-17", "17-18", "18-19", "19-20", "20-21", "21-22"]

# SHA-256 of the files at commit 87960c2 (bytes as served by GitHub).
CHECKSUMS = {
    "bundesliga/players_bundesliga_16-17.csv": "04f6e32575b5cabbcb27bc00e2a258a7ffae178fbbcec6805531a89886d6045e",
    "bundesliga/players_bundesliga_17-18.csv": "a6cbd24f282002d4082736eaaa2fc3a9cae84ab4ffc61a854198fb64d7f9ff78",
    "bundesliga/players_bundesliga_18-19.csv": "81ae8ad2e28b13f05a33665f01c760aa66eb83d76ccbb116efdd9da9622d7046",
    "bundesliga/players_bundesliga_19-20.csv": "d52be8e763db4a47ac33db332902e0f99866c11db0750ddb1ede60f3bbf8cd92",
    "bundesliga/players_bundesliga_20-21.csv": "052acd11725c486ad09f5515d415d9b9fe755783dfaaf7859f0acd1dc32c362c",
    "bundesliga/players_bundesliga_21-22.csv": "5cbc90124d7dbd293f1030750126fe55bd9562397724c329a2b0cbc91853fcb3",
    "epl/players_epl_16-17.csv": "1d42bab39747479535e581c570fb9cfed17687fd7147fd9ae6d410f8b748df84",
    "epl/players_epl_17-18.csv": "94388473d4b00e3a932f32aebe9309a4ba9cc57712f0705916d2ad6c1967b0f7",
    "epl/players_epl_18-19.csv": "900f8bb7cbb6ac5744474c8af9aa9a203d5de6fa1c3beb1d73811535bdb8dc6d",
    "epl/players_epl_19-20.csv": "b01f676a7d491453b0173d89ace17c794dfe2b0b5db5ba01f1e01023c1d9548b",
    "epl/players_epl_20-21.csv": "decc79f6bb1e036cd9174dec2a75fee0b2b629e119c84fde973495cd1c11f6d7",
    "epl/players_epl_21-22.csv": "e36a10087cabe88813147303be39f16528d2e20c5ff8e608823613628dc9b1ca",
    "la_liga/players_la_liga_16-17.csv": "57168a4dd0a5e52e85040a3cdc22b77a05fcaffd98c5dd83dd6b34cf350936e3",
    "la_liga/players_la_liga_17-18.csv": "c38ba9e50e6d98c654b78674075da9a1c813296f74a5c091be6c317582794679",
    "la_liga/players_la_liga_18-19.csv": "59607d3641bf1812b351889824a3386ce590833c45e844920f8790cc7a19b572",
    "la_liga/players_la_liga_19-20.csv": "3f5100a34bca60c6582d1537b73ce421e1609d847f3612d2a6b32c1c094038c1",
    "la_liga/players_la_liga_20-21.csv": "de478ac1506ddb621669b4cea12e8ffbba4cbc96fc5bafb567e15dbf338cd873",
    "la_liga/players_la_liga_21-22.csv": "5519723776cb94c4461e17eb5afbfcb14bfdee7a23d229b86e872f89590a9f33",
    "ligue_1/players_ligue_1_16-17.csv": "cb42be42a168db2443e74078526a2541a14a2d7b989742985ede0461821d64cf",
    "ligue_1/players_ligue_1_17-18.csv": "186940d0990530ee08410a5317e0f921ef0f2f32ee9e85c57f7dc1ea55c83ab5",
    "ligue_1/players_ligue_1_18-19.csv": "b3474a34a5ff63318417c4dac8882c3d865e330451fd5342c9cb7649c6bc7a95",
    "ligue_1/players_ligue_1_19-20.csv": "ba6c7b1969701573e606b9eef8645cee0b750cacb779d8eaf53e199c870df6cb",
    "ligue_1/players_ligue_1_20-21.csv": "4c87aec20ab68b13461fc0ee18cf8257a44e920c5a7bffb041ddd0e8fde4be57",
    "ligue_1/players_ligue_1_21-22.csv": "a01b8af849ebbb09a835e28fb61ba16749e38616b17e0e0061f64dd55e91d013",
    "serie_a/players_serie_a_16-17.csv": "97d1f83e66fcef5b8eaad0a635c835cc431d85c851d52ee6e06cbe3066ca43cd",
    "serie_a/players_serie_a_17-18.csv": "bd2750485e65319e12d996a44f3198fbc52ecfcd45215554f211136a9d96de9f",
    "serie_a/players_serie_a_18-19.csv": "59b8cb789a2fb2ce2eeb74efe08aa04beb4a0983427dd52d0c8a8dd74f4e3cae",
    "serie_a/players_serie_a_19-20.csv": "1ce73df0a885bc799581a029be6d35df8be19577c7036e49b856439bc612ada9",
    "serie_a/players_serie_a_20-21.csv": "b16601c5b51063abe7ff4ae368b425c514d7989dcdcfaa070439b3169143d9f6",
    "serie_a/players_serie_a_21-22.csv": "a01d81f08234c7ae82c3543b0faf80d0760f49cebd9d7b4376f1748dda17eb3b",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=RAW_UNDERSTAT,
                        help="destination folder (default: data/raw/understat)")
    parser.add_argument("--force", action="store_true", help="download again")
    args = parser.parse_args()

    problems = []
    for league in LEAGUES:
        for season in SEASONS:
            name = f"players_{league}_{season}.csv"
            target = args.out / league / name
            target.parent.mkdir(parents=True, exist_ok=True)
            if args.force or not target.exists():
                url = f"{BASE_URL}/{league}/{name}"
                print(f"downloading {url}")
                urllib.request.urlretrieve(url, target)
            expected = CHECKSUMS.get(f"{league}/{name}")
            if expected and sha256(target) != expected:
                problems.append(f"{league}/{name}")

    if problems:
        print("Checksum mismatch (the files differ from the version of the study):")
        for p in problems:
            print("  ", p)
        sys.exit(1)
    print(f"Understat files ready in {args.out}")


if __name__ == "__main__":
    main()
