"""Roster / rotation / injury checks and the Nov 27-28, 2026 regressions.

Run: python -m pytest Cubs/test_mlb_roster.py

No network. Every Stats API response is a hand-written fixture below, shaped
like the live payloads read on 2026-11-30 (roster[].person / position /
status, person.stats[].splits[].stat.gamesStarted, transactions[].date /
effectiveDate / description / person.id). Any attempt to open a socket or
call urlopen fails the test. Expected values are worked out by hand from
the fixtures, not from the code under test.
"""

import importlib.util
import io
import json
import os
import shutil
import socket
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("mlb_roster_under_test", os.path.join(HERE, "mlb_roster.py"))
roster_mod = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = roster_mod
_spec.loader.exec_module(roster_mod)


class NetworkTouched(RuntimeError):
    """Not an OSError on purpose: the checker must not turn it into a HOLD."""


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*_args, **_kwargs):
        raise NetworkTouched("test tried to reach the network")

    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


# ---------------------------------------------------------------------------
# Fixtures (hand-written; values mirror the live 2026-11-30 read)
# ---------------------------------------------------------------------------

def _player(pid, full, first, last, pos, status_code, status_desc, gs=None, splits=None):
    person = {"id": pid, "fullName": full, "firstName": first, "lastName": last, "useLastName": last}
    if splits is not None:
        person["stats"] = [{"type": {"displayName": "season"}, "group": {"displayName": "pitching"}, "splits": splits}]
    elif gs is not None:
        person["stats"] = [{
            "type": {"displayName": "season"},
            "group": {"displayName": "pitching"},
            "splits": [{"season": "2026", "stat": {"gamesStarted": gs}}],
        }]
    ptype = "Pitcher" if pos == "P" else "Outfielder"
    return {
        "person": person,
        "position": {"abbreviation": pos, "type": ptype},
        "status": {"code": status_code, "description": status_desc},
        "parentTeamId": 112,
    }


ROGERS, CABRERA, ASSAD, BROWN = 669432, 665795, 665871, 676962
HORTON, STEELE, GARRETT, JMURRAY = 690990, 657006, 666129, 681151
BJMURRAY, PCA, PALENCIA = 681230, 691718, 694037

# Offseason 40-man, Nov 2026. Established starters (5+ GS, not IL), by hand:
# Rogers 30, Cabrera 15, Assad 11, Brown 8 -> backed count 4.
NOV_ROSTER = {"roster": [
    _player(ROGERS, "Trevor Rogers", "Trevor", "Rogers", "P", "A", "Active", 30),
    _player(CABRERA, "Edward Cabrera", "Edward", "Cabrera", "P", "A", "Active", 15),
    _player(ASSAD, "Javier Assad", "Javier", "Assad", "P", "A", "Active", 11),
    _player(BROWN, "Ben Brown", "Ben", "Brown", "P", "A", "Active", 8),
    _player(HORTON, "Cade Horton", "Cade", "Horton", "P", "A", "Active", 2),
    _player(STEELE, "Justin Steele", "Justin", "Steele", "P", "A", "Active", None),
    _player(GARRETT, "Braxton Garrett", "Braxton", "Garrett", "P", "A", "Active", 2),
    _player(JMURRAY, "Jayden Murray", "Jayden", "Murray", "P", "A", "Active", 0),
    _player(BJMURRAY, "BJ Murray Jr.", "BJ", "Murray", "3B", "A", "Active", None),
    _player(PCA, "Pete Crow-Armstrong", "Pete", "Crow-Armstrong", "CF", "A", "Active", None),
]}

# In-season 40-man, Aug 22 2026. Steele D60, Cabrera D15, Brown D60, Horton D60.
# Established and not IL, by hand: Rogers is not a Cub yet; Assad 11 -> count 1.
AUG_ROSTER = {"roster": [
    _player(ASSAD, "Javier Assad", "Javier", "Assad", "P", "A", "Active", 11),
    _player(CABRERA, "Edward Cabrera", "Edward", "Cabrera", "P", "D15", "Injured 15-Day", 15),
    _player(BROWN, "Ben Brown", "Ben", "Brown", "P", "D60", "Injured 60-Day", 8),
    _player(HORTON, "Cade Horton", "Cade", "Horton", "P", "D60", "Injured 60-Day", 2),
    _player(STEELE, "Justin Steele", "Justin", "Steele", "P", "D60", "Injured 60-Day", None),
    _player(PALENCIA, "Daniel Palencia", "Daniel", "Palencia", "P", "A", "Active", 0),
]}


def _tx(pid, name, when, text):
    return {"person": {"id": pid, "fullName": name}, "date": when, "effectiveDate": when, "description": text}


TRANSACTIONS = {
    (STEELE, 2025): [
        _tx(STEELE, "Justin Steele", "2025-04-09", "Chicago Cubs placed LHP Justin Steele on the 15-day injured list retroactive to April 8, 2025. Left elbow tendinitis."),
        _tx(STEELE, "Justin Steele", "2025-11-06", "Chicago Cubs activated LHP Justin Steele from the 60-day injured list."),
    ],
    (STEELE, 2026): [
        _tx(STEELE, "Justin Steele", "2026-03-25", "Chicago Cubs placed LHP Justin Steele on the 60-day injured list. Left elbow injury."),
        _tx(STEELE, "Justin Steele", "2026-09-02", "Chicago Cubs sent LHP Justin Steele on a rehab assignment to Iowa Cubs."),
        _tx(STEELE, "Justin Steele", "2026-11-02", "Chicago Cubs activated LHP Justin Steele from the 60-day injured list."),
    ],
    (HORTON, 2026): [
        _tx(HORTON, "Cade Horton", "2026-04-04", "Chicago Cubs placed RHP Cade Horton on the 15-day injured list retroactive to April 4, 2026. Right forearm strain."),
        _tx(HORTON, "Cade Horton", "2026-04-18", "Chicago Cubs transferred RHP Cade Horton from the 15-day injured list to the 60-day injured list. Right forearm strain."),
        _tx(HORTON, "Cade Horton", "2026-11-02", "Chicago Cubs activated RHP Cade Horton from the 60-day injured list."),
    ],
    (BROWN, 2026): [
        _tx(BROWN, "Ben Brown", "2026-06-21", "Chicago Cubs placed RHP Ben Brown on the 15-day injured list retroactive to June 21, 2026. Neck strain."),
        _tx(BROWN, "Ben Brown", "2026-08-03", "Chicago Cubs transferred RHP Ben Brown from the 15-day injured list to the 60-day injured list. Neck strain."),
        _tx(BROWN, "Ben Brown", "2026-11-02", "Chicago Cubs activated RHP Ben Brown from the 60-day injured list."),
    ],
    (PALENCIA, 2026): [
        _tx(PALENCIA, "Daniel Palencia", "2026-08-17", "Chicago Cubs placed RHP Daniel Palencia on the 60-day injured list. Right elbow inflammation."),
        _tx(PALENCIA, "Daniel Palencia", "2026-08-21", "Chicago Cubs activated RHP Daniel Palencia from the 60-day injured list."),
    ],
}


class FakeFeed:
    """Serves fixtures by URL and counts calls. Unknown URLs are a test bug."""

    def __init__(self, rosters, transactions=None, fail_transactions=False):
        self.rosters = rosters
        self.transactions = transactions if transactions is not None else TRANSACTIONS
        self.fail_transactions = fail_transactions
        self.calls = []

    def __call__(self, url):
        self.calls.append(url)
        parsed = urllib.parse.urlparse(url)
        query = dict(urllib.parse.parse_qsl(parsed.query))
        assert parsed.netloc == "statsapi.mlb.com", url
        if parsed.path == "/api/v1/teams/112/roster":
            assert query["rosterType"] == "40Man"
            assert "gamesStarted" not in query  # stats come from the hydrate
            assert "stats(type=season" in query["hydrate"]
            return self.rosters[query["date"]]
        if parsed.path == "/api/v1/transactions":
            if self.fail_transactions:
                raise OSError("transactions endpoint down")
            pid = int(query["playerId"])
            year = int(query["startDate"][:4])
            assert query["startDate"] == f"{year}-01-01"
            return {"transactions": list(self.transactions.get((pid, year), []))}
        if parsed.path == "/api/v1/schedule":
            return {"dates": []}
        raise AssertionError(f"unexpected URL {url}")


def _feed():
    return FakeFeed({"2026-11-27": NOV_ROSTER, "2026-11-28": NOV_ROSTER, "2026-08-22": AUG_ROSTER})


def _check(text, date="2026-11-28", feed=None, label="03-social-posts-x.md"):
    feed = feed or _feed()
    api = roster_mod.RosterAPI(feed)
    roster = api.roster(date)
    return roster_mod.check_items([(label, text)], roster, api)


# Verbatim from ctx/2026-11-28/03-social-posts-x.md (Story 3, posted Nov 28).
NOV28_STORY3 = """Where the Cubs 2027 rotation stands — right now, post-Itoh:

LOCKED IN
▸ Rogers (5yr/$120M — official)
▸ Itoh (agreed, pending physical)
▸ Javier Assad

RETURNING MID-2027
▸ Steele · Horton · Ben Brown

That's SIX starters. All before the lockout even closes.

#Cubs"""

# Verbatim from ctx/2026-11-28/03-social-posts-x.md (Story 5 recap line 108).
NOV28_RECAP_LINE = (
    "> 📋 The Cubs' 2027 rotation through today: Rogers · Itoh · Assad · "
    "Steele (TJ rehab) · Horton (mid-2027) · Ben Brown (first half)"
)

# Verbatim from ctx/2026-11-27/03-social-posts-x.md (Story 5, posted Nov 27).
NOV27_STORY5 = """Trevor Rogers ($120M) and Teruaki Sato ($120M) = $240 million in one week. Biggest Cubs offseason in years. And Hoyer still has work to do.

Rotation: Rogers + Assad + Horton (mid-2027) = TWO starters for Opening Day. King or Itoh is the difference. Four days left.

#Cubs"""

# Verbatim from ctx/2026-11-27/03-social-posts-x.md (Story 4).
NOV27_STORY4 = """Kevin Gausman signed with Detroit (1yr/$25M), and the final accounting is done: FIVE STARTERS from the 2026 Cubs rotation — Imanaga, Gausman, Peterson, Boyd, Holmes — are now playing elsewhere.

Rogers is here. Assad is here. King or Itoh still out there. Four days. ⚾"""


def _joined(issues):
    return "\n".join(issues)


# ---------------------------------------------------------------------------
# Nov 27 / Nov 28 regressions: must HOLD
# ---------------------------------------------------------------------------

def test_nov28_six_starters_post_holds_on_count_status_and_omission():
    issues = _check(NOV28_STORY3)
    text = _joined(issues)
    # Over-count: copy says 6, the fixture backs 4 (Rogers, Cabrera, Assad, Brown).
    assert any("claims 6 starters (over-count)" in i and "backs 4" in i for i in issues)
    # RETURNING MID-2027 binds the three names under the heading; all are Active.
    for name in ("Justin Steele", "Cade Horton", "Ben Brown"):
        assert any(f'"RETURNING MID-2027" for {name}' in i and "Active" in i for i in issues), name
    assert "2026-11-02: Chicago Cubs activated LHP Justin Steele from the 60-day injured list" in text
    # Cabrera (15 GS) is left out of the list.
    assert any("rotation list" in i and "Edward Cabrera (15 GS)" in i for i in issues)
    # Rogers, Assad and Brown are listed, so they are not reported missing.
    omission = [i for i in issues if "rotation list" in i][0]
    assert "Trevor Rogers" not in omission.split("leaves out", 1)[1]


def test_nov28_recap_steele_tj_rehab_holds():
    issues = _check(NOV28_RECAP_LINE)
    assert any('"TJ rehab" for Justin Steele' in i for i in issues)
    assert any('"mid-2027" for Cade Horton' in i for i in issues)
    assert any('"first half" for Ben Brown' in i for i in issues)
    assert any("rotation list" in i and "Edward Cabrera (15 GS)" in i for i in issues)


def test_nov27_two_starters_post_holds():
    issues = _check(NOV27_STORY5, date="2026-11-27")
    assert any("claims 2 starters (under-count)" in i and "backs 4" in i for i in issues)
    assert any('"mid-2027" for Cade Horton' in i for i in issues)
    omission = [i for i in issues if "rotation list" in i]
    assert len(omission) == 1
    assert "Edward Cabrera (15 GS)" in omission[0] and "Ben Brown (8 GS)" in omission[0]


def test_departed_count_cannot_be_computed_and_holds():
    issues = _check(NOV27_STORY4, date="2026-11-27")
    assert len(issues) == 1
    assert "count of 5 starters who left" in issues[0]
    assert "cannot be computed" in issues[0]


# ---------------------------------------------------------------------------
# Counts
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("copy, claimed, direction", [
    ("That's FIVE starters.", 5, "over-count"),
    ("Cubs have exactly 6 starters right now.", 6, "over-count"),
    ("Cubs have only 3 starters.", 3, "under-count"),
    ("Cubs have ZERO confirmed starters for 2027.", 0, "under-count"),
    ("The Cubs have no healthy starters.", 0, "under-count"),
    ("= TWO starters for Opening Day", 2, "under-count"),
    ("Javier Assad is the only arm on the roster.", 1, "under-count"),
])
def test_over_and_under_counts_hold(copy, claimed, direction):
    issues = _check(copy)
    assert len(issues) == 1, issues
    assert f"claims {claimed} starters ({direction})" in issues[0]
    assert "backs 4" in issues[0]


@pytest.mark.parametrize("copy", [
    "The Cubs have FOUR starters with 5+ starts: Rogers, Cabrera, Assad and Ben Brown.",
    "That's 4 starters on the 40-man.",
    "2027 rotation: Rogers · Cabrera · Assad · Ben Brown · Itoh",
    "Rogers is here. Assad is here. Four days left.",
])
def test_backed_copy_passes(copy):
    assert _check(copy) == []


@pytest.mark.parametrize("copy", [
    "The Cubs need two more starters.",
    "Itoh slots in as the No. 4 starter.",
    "He was one of the starters in 2025.",
    "Rosenthal expects the Cubs to add two starters.",
    "Cubs have no signed starters yet.",
])
def test_needs_ranks_and_signings_are_not_staff_counts(copy):
    assert roster_mod.count_claims("x", copy) == []


def test_in_season_count_excludes_injured_list():
    # Aug 22 fixture: Assad is the only established starter not on the IL.
    assert _check("That's ONE starter healthy.", date="2026-08-22") == []
    issues = _check("Cubs have three starters.", date="2026-08-22")
    assert len(issues) == 1 and "backs 1" in issues[0]


# ---------------------------------------------------------------------------
# Injury / return wording
# ---------------------------------------------------------------------------

def test_injury_claim_against_active_status_holds_and_il_status_passes():
    copy = "Steele is rehabbing from Tommy John."
    offseason = _check(copy, date="2026-11-28")
    assert offseason and all("Justin Steele" in i for i in offseason)
    assert "2026-11-02" in offseason[0]
    assert "routine" in offseason[0]  # offseason 60-day activation note
    # On Aug 22 Steele is on the 60-day IL, so the same wording is backed.
    assert _check(copy, date="2026-08-22") == []


def test_reported_activation_matches_feed():
    copy = "- Daniel Palencia ACTIVATED from 60-day IL — returned to bullpen Friday."
    assert _check(copy, date="2026-08-22") == []


def test_bullet_note_is_not_a_heading_for_the_lines_below():
    copy = "\n".join([
        "- Completed five rehab outings before activation",
        "- Javier Assad threw two innings",
    ])
    assert _check(copy, date="2026-08-22") == []


def test_out_until_and_parenthetical_bind_to_the_right_player():
    issues = _check("Rogers is the ace, Horton out until July 2027.")
    assert len(issues) == 1 and "Cade Horton" in issues[0]
    issues = _check("Assad (returning) and Horton (mid-2027).")
    assert len(issues) == 1 and "Cade Horton" in issues[0]


def test_ambiguous_surname_is_unverifiable():
    issues = _check("Murray (TJ rehab) is out.")
    assert len(issues) == 1
    assert "ambiguous" in issues[0] and "Jayden Murray" in issues[0] and "BJ Murray Jr." in issues[0]


def test_latest_il_transaction_has_no_write_day_window():
    feed = _feed()
    api = roster_mod.RosterAPI(feed)
    # On 2026-02-15 nothing has happened in 2026 yet; the lookup walks back to 2025.
    tx = api.latest_il_transaction(STEELE, "2026-02-15")
    assert tx.date == "2025-11-06"
    assert tx.is_activation
    years = [dict(urllib.parse.parse_qsl(urllib.parse.urlparse(u).query))["startDate"][:4] for u in feed.calls]
    assert years == ["2026", "2025"]
    # A later 2026 transaction after the as-of date is ignored.
    tx = api.latest_il_transaction(STEELE, "2026-06-01")
    assert tx.date == "2026-03-25" and not tx.is_activation
    # No IL history at all: eight seasons searched, then None.
    feed2 = _feed()
    api2 = roster_mod.RosterAPI(feed2)
    assert api2.latest_il_transaction(ROGERS, "2026-11-28") is None
    assert len(feed2.calls) == roster_mod.IL_LOOKBACK_SEASONS


def test_transactions_failure_makes_injury_claim_unverifiable():
    feed = FakeFeed({"2026-11-28": NOV_ROSTER}, fail_transactions=True)
    issues = _check("Steele (TJ rehab)", feed=feed)
    assert len(issues) == 1
    assert "Unverifiable. HOLD" in issues[0]


# ---------------------------------------------------------------------------
# Rotation omissions
# ---------------------------------------------------------------------------

def test_rotation_list_omission_is_a_finding():
    issues = _check("Projected rotation: Rogers + Assad + Ben Brown + Itoh")
    assert len(issues) == 1
    assert "Edward Cabrera (15 GS)" in issues[0]
    assert "Javier Assad" not in issues[0].split("leaves out", 1)[1]


def test_bulleted_rotation_under_an_intro_line():
    copy = "\n".join([
        "### Rotation",
        "- Trevor Rogers",
        "- Javier Assad",
        "- Edward Cabrera",
    ])
    issues = _check(copy)
    assert len(issues) == 1 and "Ben Brown (8 GS)" in issues[0]


def test_departed_and_need_lines_are_not_rotation_lists():
    assert _check("Rotation losses: Imanaga, Gausman, Rogers, Assad — all free agents.") == []
    assert _check("Cubs still need rotation help beyond Rogers and Assad.") == []
    # A bullet that mentions the rotation does not own its sibling bullets.
    copy = "\n".join([
        "- Expected to slot as the No. 4 or No. 5 in the 2027 rotation",
        "- Trevor Rogers passed his physical",
        "- Javier Assad is arbitration-eligible",
    ])
    assert _check(copy) == []


# ---------------------------------------------------------------------------
# Feed failure, caching, payload parsing
# ---------------------------------------------------------------------------

def _folder_with(files):
    folder = tempfile.mkdtemp()
    for name, text in files.items():
        with open(os.path.join(folder, name), "w", encoding="utf-8") as handle:
            handle.write(text)
    return folder


def test_network_failure_is_unverifiable_hold():
    def down(_url):
        raise OSError("statsapi unreachable")

    folder = _folder_with({"03-social-posts-x.md": NOV28_STORY3})
    try:
        report = roster_mod.check_content_folder(folder, "2026-11-28", fetch=down)
        assert report["blocking"] is True
        assert "unverifiable -> HOLD" in report["markdown"]
        with open(os.path.join(folder, "03-social-posts-x.md"), "w", encoding="utf-8") as handle:
            handle.write("Itoh's introductory press conference is Tuesday.\n")
        clear = roster_mod.check_content_folder(folder, "2026-11-28", fetch=down)
        assert clear["blocking"] is False
    finally:
        shutil.rmtree(folder)


def test_default_fetch_failure_through_urlopen_is_a_hold(monkeypatch):
    def refuse(*_args, **_kwargs):
        raise urllib.error.URLError("no route")

    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    folder = _folder_with({"03-social-posts-x.md": "That's SIX starters.\n"})
    try:
        report = roster_mod.check_content_folder(folder, "2026-11-28")
    finally:
        shutil.rmtree(folder)
    assert report["blocking"] is True
    assert "unverifiable -> HOLD" in report["markdown"]


def test_tests_cannot_reach_the_network():
    with pytest.raises(NetworkTouched):
        roster_mod.http_get_json("https://statsapi.mlb.com/api/v1/teams/112/roster")


def test_cache_is_per_run_and_reused():
    feed = _feed()
    api = roster_mod.RosterAPI(feed)
    api.roster("2026-11-28")
    api.roster("2026-11-28")
    api.latest_il_transaction(STEELE, "2026-11-28")
    api.latest_il_transaction(STEELE, "2026-11-28")
    assert len(feed.calls) == 2
    assert len(roster_mod.RosterAPI(feed).roster("2026-11-28").players) == 10
    assert len(feed.calls) == 3


def test_games_started_prefers_total_split_then_sums_team_splits():
    total = {"stats": [{"splits": [
        {"team": {"id": 110}, "stat": {"gamesStarted": 18}},
        {"team": {"id": 112}, "stat": {"gamesStarted": 12}},
        {"stat": {"gamesStarted": 30}},
    ]}]}
    assert roster_mod._games_started(total) == 30
    teams_only = {"stats": [{"splits": [
        {"team": {"id": 110}, "stat": {"gamesStarted": 18}},
        {"team": {"id": 112}, "stat": {"gamesStarted": 12}},
    ]}]}
    assert roster_mod._games_started(teams_only) == 30
    assert roster_mod._games_started({}) is None


def test_stats_season_and_bad_payloads():
    from datetime import date

    assert roster_mod.stats_season(date(2026, 11, 28)) == 2026
    assert roster_mod.stats_season(date(2027, 3, 15)) == 2026
    assert roster_mod.stats_season(date(2027, 7, 1)) == 2027
    with pytest.raises(roster_mod.RosterUnavailable):
        roster_mod.roster_from_payload({"roster": []}, "2026-11-28", 2026)
    with pytest.raises(roster_mod.RosterUnavailable):
        roster_mod.roster_from_payload({"message": "error"}, "2026-11-28", 2026)


def test_content_data_posts_are_checked_and_cli_exits_2(monkeypatch, capsys):
    payload = {"stories": [{"story_num": 3, "title": "2027 Rotation", "x_posts": [{"text": NOV28_STORY3}]}]}
    folder = _folder_with({"07-content-data.json": json.dumps(payload)})
    try:
        monkeypatch.setattr(roster_mod, "http_get_json", _feed())
        code = roster_mod.main(["--date", "2026-11-28", "--check", folder])
    finally:
        shutil.rmtree(folder)
    out = capsys.readouterr().out
    assert code == 2
    assert "07-content-data.json story 3 post" in out
    assert "**Result: HOLD.**" in out


# ---------------------------------------------------------------------------
# claim-patterns.py surfaces the claims
# ---------------------------------------------------------------------------

def _claim_patterns():
    spec = importlib.util.spec_from_file_location("cubs_claim_patterns_test", os.path.join(HERE, "claim-patterns.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_claim_patterns_surface_nov27_and_nov28_claims():
    patterns = _claim_patterns()
    claims = []
    patterns.extract_niche_claims(NOV28_STORY3 + "\n" + NOV28_RECAP_LINE, claims, "3")
    counts = [c for c in claims if c["type"] == "Roster count"]
    injuries = [c for c in claims if c["type"] == "Injury/Return"]
    assert [c["value"] for c in counts] == ["SIX starters"]
    assert all(c["priority"] == 1 for c in counts + injuries)
    values = {c["value"] for c in injuries}
    assert {"RETURNING MID-2027", "TJ rehab", "mid-2027", "first half"} <= values

    claims = []
    patterns.extract_niche_claims(NOV27_STORY5, claims, "5")
    assert [c["value"] for c in claims if c["type"] == "Roster count"] == ["TWO starters"]
    assert "mid-2027" in {c["value"] for c in claims if c["type"] == "Injury/Return"}


# ---------------------------------------------------------------------------
# verify-facts.py wiring
# ---------------------------------------------------------------------------

def _verify_facts(path):
    spec = importlib.util.spec_from_file_location("verify_facts_roster_test", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


ENGINE_SCRIPTS = os.path.join(HERE, "..", "_engine", "scripts")


def test_verify_facts_loads_roster_checker_only_for_niches_that_have_it():
    verify = _verify_facts(os.path.join(ENGINE_SCRIPTS, "verify-facts.py"))
    assert callable(verify.load_official_roster_checker(HERE))
    assert callable(verify.load_official_schedule_checker(HERE))
    empty = tempfile.mkdtemp()
    try:
        assert verify.load_official_roster_checker(empty) is None
        assert verify.load_official_schedule_checker(empty) is None
    finally:
        shutil.rmtree(empty)


class _FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        self.close()
        return False


def test_verify_facts_fails_on_a_roster_finding(monkeypatch):
    """End to end: verify-facts exits 2 and logs the roster section, like a schedule finding."""
    feed = _feed()

    def fake_urlopen(request, timeout=None):
        url = request.full_url if hasattr(request, "full_url") else request
        return _FakeResponse(json.dumps(feed(url)).encode("utf-8"))

    root = tempfile.mkdtemp()
    try:
        shutil.copytree(os.path.join(HERE, "..", "_engine", "scripts"), os.path.join(root, "_engine", "scripts"),
                        ignore=shutil.ignore_patterns("__pycache__", ".gemini-key"))
        niche = os.path.join(root, "Cubs")
        os.makedirs(niche)
        for name in ("niche-config.yaml", "claim-patterns.py", "mlb_roster.py", "mlb_schedule.py"):
            shutil.copy(os.path.join(HERE, name), niche)
        folder = os.path.join(niche, "cubs-content-2026-11-28")
        os.makedirs(folder)
        with open(os.path.join(folder, "00-daily-brief.md"), "w", encoding="utf-8") as handle:
            handle.write("# Brief\n\n### STORY 3: 2027 Rotation\n**Tier:** 2\n")
        with open(os.path.join(folder, "03-social-posts-x.md"), "w", encoding="utf-8") as handle:
            handle.write("### STORY 3: 2027 Rotation\n\n```\n" + NOV28_STORY3 + "\n```\n")

        monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
        monkeypatch.setattr(sys, "argv", ["verify-facts.py", "--niche", "Cubs", "2026-11-28", "--facts"])
        verify = _verify_facts(os.path.join(root, "_engine", "scripts", "verify-facts.py"))
        with pytest.raises(SystemExit) as exited:
            verify.main()
        assert exited.value.code == 2
        with open(os.path.join(folder, "06-fact-check-log.md"), encoding="utf-8") as handle:
            log = handle.read()
        assert "## Official MLB Roster (2026-11-28)" in log
        assert "**Result: HOLD.**" in log
        assert "Roster count" in log and "Injury/Return" in log
    finally:
        shutil.rmtree(root)
