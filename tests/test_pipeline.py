"""Quick tests on a small FABRICATED sample (invented players, clubs and numbers).

No real data is used here: the tests run without downloading anything.
"""

import pandas as pd
import pytest

from salaries import merge, models, rankings, sofifa, understat

# --- Fabricated SoFIFA files (two editions) --------------------------------

SOFIFA_COLUMNS = ["ID", "Name", "Age", "Club", "Wage"] + sofifa.TOP_SKILLS


def sofifa_row(name, age, club, wage, position="ST"):
    ratings = {skill: 60.0 for skill in sofifa.TOP_SKILLS}
    ratings["Position"] = f'<span class="pos pos25">{position}'
    return {"ID": 1, "Name": name, "Age": age, "Club": club, "Wage": wage, **ratings}


@pytest.fixture
def raw_sofifa(tmp_path):
    folder = tmp_path / "sofifa"
    folder.mkdir()
    pd.DataFrame([
        sofifa_row(" A. Invented", 25, "Fake Town FC", "€50K"),
        sofifa_row(" B. Madeup", 30, "FC Bayern München", "€120K", "CB"),
        sofifa_row(" C. Lowpaid", 19, "Fake Town FC", "€900"),       # removed: wage <= 1,000
        sofifa_row(" D. Homonym", 22, "Fake Town FC", "€10K"),
        sofifa_row(" D. Homonym", 22, "Fake Town FC", "€12K"),       # duplicate name
    ]).to_csv(folder / "FIFA17_official_data.csv", index=False)
    pd.DataFrame([
        sofifa_row(" A. Invented", 26, "Fake Town FC", "€60K"),
    ]).to_csv(folder / "FIFA23_official_data.csv", index=False)  # removed: FIFA 23
    return folder


@pytest.fixture
def raw_understat(tmp_path):
    folder = tmp_path / "understat"
    rows = [
        {"id": 1, "player_name": "Alan Invented", "team_title": "Fake Town FC", "position": "F S"},
        {"id": 2, "player_name": "Bob Madeup", "team_title": "Bayern Munich", "position": "D"},
        {"id": 3, "player_name": "Dan Homonym", "team_title": "Fake Town FC", "position": "M"},
        {"id": 4, "player_name": "Eve Nomatch", "team_title": "Fake Town FC", "position": "M"},
    ]
    stats = {col: 1 for col in models.UNDERSTAT_FEATURES}
    for league in ["epl", "la_liga"]:
        (folder / league).mkdir(parents=True)
    pd.DataFrame([{**r, **stats} for r in rows]).to_csv(
        folder / "epl" / "players_epl_16-17.csv", index=False)
    pd.DataFrame([{**rows[0], **stats}]).to_csv(
        folder / "la_liga" / "players_la_liga_15-16.csv", index=False)  # removed: before 2017
    return folder


# --- Tests ------------------------------------------------------------------

def test_clean_wage():
    assert sofifa.clean_wage("€525K") == 525000.0
    assert sofifa.clean_wage("€950") == 950.0


def test_file_names():
    assert sofifa.year_from_filename("FIFA17_official_data.csv") == 2017
    assert understat.season_end_year("players_epl_16-17.csv") == 2017
    assert understat.league_from_filename("players_la_liga_16-17.csv") == "liga"
    assert understat.league_from_filename("players_serie_a_16-17.csv") == "a"


def test_load_wages(raw_sofifa):
    wages = sofifa.load_wages(raw_sofifa)
    assert set(wages["year"]) == {2017}
    assert (wages["Wage"] > 1000).all()
    assert "Bayern Munich" in set(wages["Club"])
    assert len(wages) == 4


def test_load_players(raw_understat):
    players = understat.load_players(raw_understat)
    assert set(players["year"]) == {2017}
    assert len(players) == 4


def test_merge(raw_sofifa, raw_understat):
    wages = sofifa.load_wages(raw_sofifa)
    players = understat.load_players(raw_understat)
    merged = merge.merge_sources(players, wages)
    # Invented and Madeup are matched; the homonyms are dropped; Nomatch has no wage.
    assert sorted(merged["player_name"]) == ["Alan Invented", "Bob Madeup"]
    assert merged.set_index("player_name").loc["Bob Madeup", "Wage"] == 120000.0


def test_design_matrix_and_rankings(raw_sofifa, raw_understat):
    merged = merge.merge_sources(understat.load_players(raw_understat),
                                 sofifa.load_wages(raw_sofifa))
    X, y = models.design_matrix(merged, "understat")
    assert list(X.columns[:14]) == models.UNDERSTAT_FEATURES
    assert {"D", "F S", "epl", "2017"} <= set(X.columns)
    gaps = rankings.add_gaps(merged, [40000.0, 150000.0])
    assert rankings.overpaid(gaps, 1)["player_name"].iloc[0] == "Alan Invented"
    assert rankings.underpaid(gaps, 1)["gap"].iloc[0] == -30000.0
    assert gaps["season"].iloc[0] == "2016-2017"


def test_rmse():
    assert models.rmse([0, 0], [3, 4]) == pytest.approx((12.5) ** 0.5)
