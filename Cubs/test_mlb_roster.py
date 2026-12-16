"""Roster / rotation / injury checks and the Nov 27-28, 2026 regressions.

Run: python -m pytest Cubs/test_mlb_roster.py

No network. Every Stats API response is a hand-written fixture below, shaped
like the live payloads read on 2026-11-30 (roster[].person / position /
status, person.stats[].splits[].stat.gamesStarted, transactions[].date /
effectiveDate / description / person.id). Any attempt to open a socket or
call urlopen fails the test. Expected values are worked out by hand from
the fixtures, not from the code under test. The verify-facts tests run in a
subprocess so its Windows stdout re-wrap cannot break this process.
"""

import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import textwrap
import time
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
BJMURRAY, PCA, PALENCIA, WICKS = 681230, 691718, 694037, 696136

# Offseason 40-man, Nov 2026. Active pitchers with 5+ GS, by hand:
# Rogers 30, Cabrera 15, Assad 11, Brown 8 -> 4. Wicks (6 GS) is RM, not Active.
NOV_ROSTER = {"roster": [
    _player(ROGERS, "Trevor Rogers", "Trevor", "Rogers", "P", "A", "Active", 30),
    _player(CABRERA, "Edward Cabrera", "Edward", "Cabrera", "P", "A", "Active", 15),
    _player(ASSAD, "Javier Assad", "Javier", "Assad", "P", "A", "Active", 11),
    _player(BROWN, "Ben Brown", "Ben", "Brown", "P", "A", "Active", 8),
    _player(HORTON, "Cade Horton", "Cade", "Horton", "P", "A", "Active", 2),
    _player(STEELE, "Justin Steele", "Justin", "Steele", "P", "A", "Active", None),
    _player(GARRETT, "Braxton Garrett", "Braxton", "Garrett", "P", "A", "Active", 2),
    _player(JMURRAY, "Jayden Murray", "Jayden", "Murray", "P", "A", "Active", 0),
    _player(WICKS, "Jordan Wicks", "Jordan", "Wicks", "P", "RM", "Reassigned to Minors", 6),
    _player(BJMURRAY, "BJ Murray Jr.", "BJ", "Murray", "3B", "A", "Active", None),
    _player(PCA, "Pete Crow-Armstrong", "Pete", "Crow-Armstrong", "CF", "A", "Active", None),
]}

# In-season 40-man, Aug 22 2026. Steele D60, Cabrera D15, Brown D60, Horton D60.
AUG_ROSTER = {"roster": [
    _player(ASSAD, "Javier Assad", "Javier", "Assad", "P", "A", "Active", 11),
    _player(CABRERA, "Edward Cabrera", "Edward", "Cabrera", "P", "D15", "Injured 15-Day", 15),
    _player(BROWN, "Ben Brown", "Ben", "Brown", "P", "D60", "Injured 60-Day", 8),
    _player(HORTON, "Cade Horton", "Cade", "Horton", "P", "D60", "Injured 60-Day", 2),
    _player(STEELE, "Justin Steele", "Justin", "Steele", "P", "D60", "Injured 60-Day", None),
    _player(PALENCIA, "Daniel Palencia", "Daniel", "Palencia", "P", "A", "Active", 0),
    _player(PCA, "Pete Crow-Armstrong", "Pete", "Crow-Armstrong", "CF", "A", "Active", None),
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

# Expected stats season per roster date, by hand (Jun-Dec -> same year).
SEASON_FOR = {"2026-11-27": 2026, "2026-11-28": 2026, "2026-08-22": 2026, "2026-09-05": 2026}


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
            season = SEASON_FOR.get(query["date"], int(query["date"][:4]))
            assert query["hydrate"] == f"person(stats(type=season,season={season},group=pitching))", query
            return self.rosters[query["date"]]
        if parsed.path == "/api/v1/transactions":
            if self.fail_transactions:
                raise OSError("transactions endpoint down")
            pid = int(query["playerId"])
            year = int(query["startDate"][:4])
            assert query["startDate"] == f"{year}-01-01"
            end = query["endDate"]
            assert end[:4] == str(year), url  # one season per request
            # Honour the requested end date, so a lookup past the as-of date is caught.
            rows = [t for t in self.transactions.get((pid, year), []) if t["date"] <= end]
            return {"transactions": rows}
        if parsed.path == "/api/v1/schedule":
            return {"dates": []}
        raise AssertionError(f"unexpected URL {url}")


def _feed():
    return FakeFeed({"2026-11-27": NOV_ROSTER, "2026-11-28": NOV_ROSTER, "2026-08-22": AUG_ROSTER,
                     "2026-09-05": AUG_ROSTER})


def _check(text, date="2026-11-28", feed=None, label="03-social-posts-x.md"):
    feed = feed or _feed()
    api = roster_mod.RosterAPI(feed)
    roster = api.roster(date)
    return [issue.text for issue in roster_mod.check_items([(label, text)], roster, api)]


def _phrases(text):
    return [p.text for p in roster_mod.injury_phrases(text)]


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


# ---------------------------------------------------------------------------
# Nov 27 / Nov 28 regressions: must HOLD
# ---------------------------------------------------------------------------

def test_nov28_six_starters_post_holds_on_count_status_and_omission():
    issues = _check(NOV28_STORY3)
    text = "\n".join(issues)
    # Over-count: copy says 6; the fixture has 4 Active pitchers with 5+ GS.
    assert any("claims 6 starters (over-count)" in i and ": 4 pitchers" in i for i in issues)
    for name in ("Justin Steele", "Cade Horton", "Ben Brown"):
        assert any(f'"RETURNING MID-2027" for {name}' in i and "Active (A)" in i for i in issues), name
    assert "2026-11-02: Chicago Cubs activated LHP Justin Steele from the 60-day injured list" in text
    omission = [i for i in issues if "leaves out" in i]
    assert len(omission) == 1 and "Edward Cabrera (15 GS)" in omission[0]
    left_out = omission[0].split("leaves out", 1)[1]
    assert "Trevor Rogers" not in left_out and "Ben Brown" not in left_out
    # Itoh (agreed, not yet on the 40-man) needs this run's cited article.
    assert any('names "Itoh"' in i for i in issues)


def test_nov28_recap_steele_tj_rehab_holds():
    issues = _check(NOV28_RECAP_LINE)
    assert any('"TJ rehab" for Justin Steele' in i for i in issues)
    assert any('"mid-2027" for Cade Horton' in i for i in issues)
    assert any('"first half" for Ben Brown' in i for i in issues)
    assert any("leaves out" in i and "Edward Cabrera (15 GS)" in i for i in issues)


def test_nov27_two_starters_post_holds():
    issues = _check(NOV27_STORY5, date="2026-11-27")
    # "TWO starters for Opening Day" is a projection the feed cannot compute.
    assert any("counts 2 healthy/confirmed/projected starters" in i for i in issues)
    assert any('"mid-2027" for Cade Horton' in i for i in issues)
    omission = [i for i in issues if "leaves out" in i]
    assert len(omission) == 1
    assert "Edward Cabrera (15 GS)" in omission[0] and "Ben Brown (8 GS)" in omission[0]


def test_departed_count_cannot_be_computed_and_holds():
    issues = _check(NOV27_STORY4, date="2026-11-27")
    assert len(issues) == 1
    assert "counts starters who left" in issues[0] and "cannot" in issues[0]


# ---------------------------------------------------------------------------
# Counts (F4, F12, S2)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("copy, claimed, direction", [
    ("That's FIVE starters.", 5, "over-count"),
    ("Cubs have exactly 6 starters right now.", 6, "over-count"),
    ("Cubs have only 3 starters.", 3, "under-count"),
    ("That's a six-starter staff.", 6, "over-count"),
    ("Cubs have half a dozen starters.", 6, "over-count"),
    ("Javier Assad is the only arm on the roster.", 1, "under-count"),
    ("<p>The Cubs have <strong>Two</strong> starters.</p>", 2, "under-count"),
])
def test_staff_over_and_under_counts_hold(copy, claimed, direction):
    issues = _check(copy)
    assert len(issues) == 1, issues
    assert f"claims {claimed} starters ({direction})" in issues[0]
    assert ": 4 pitchers" in issues[0]


@pytest.mark.parametrize("copy, value", [
    ("Cubs have ZERO confirmed starters for 2027.", 0),
    ("The Cubs have no healthy starters.", 0),
    ("= TWO starters for Opening Day", 2),
    ("Four healthy starters for Opening Day.", 4),  # equal to the 40-man count, still not computable
    ("Assad is the lone healthy starter.", 1),
])
def test_health_and_projection_counts_are_uncomputable(copy, value):
    issues = _check(copy)
    assert len(issues) == 1, issues
    assert f"counts {value} healthy/confirmed/projected starters" in issues[0]
    assert "Off the IL is not healthy" in issues[0]


def test_ranges_hold():
    issues = _check("The Cubs have four or five starters.")
    assert len(issues) == 1 and "range" in issues[0]


@pytest.mark.parametrize("copy", [
    "The Cubs have FOUR starters with 5+ starts: Rogers, Cabrera, Assad and Ben Brown.",
    "That's 4 starters on the 40-man.",
    "2027 rotation: Rogers · Cabrera · Assad · Ben Brown",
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
    "The Cubs' top two starters, Rogers and Cabrera, lead the staff.",
    "The Cubs used 14 different starters in 2026.",
    "Top 10 starting pitchers on the market this winter.",
    "Rogers was the Game 1 starter in the NLDS.",
    "The Brewers have five starters locked in.",
    "Assad is one starter the Cubs trust.",
    "The two starters met in 2025.",
])
def test_not_staff_counts(copy):
    assert roster_mod.count_claims("x", copy, ref_year=2027) == []


def test_other_club_count_is_not_a_cubs_claim_unless_cubs_named():
    claims = roster_mod.count_claims("x", "The Brewers have five starters; the Cubs have two starters.")
    assert [c.value for c in claims] == [5, 2]


def test_in_season_counts_hold_and_omissions_are_off():
    # Aug 22 is in season: counts are not computable; the omission check is off.
    issues = _check("The Cubs have three starters.", date="2026-08-22")
    assert len(issues) == 1 and "in season" in issues[0]
    assert _check("Rotation: Assad + Palencia", date="2026-08-22") == []


def test_optioned_pitcher_is_not_available():
    # Wicks has 6 GS but is RM (reassigned to minors): not in the count, not required.
    issues = _check("Rotation: Rogers + Cabrera + Assad + Ben Brown")
    assert issues == []


# ---------------------------------------------------------------------------
# Injury / return wording (F2, F3, F7, F13, S1)
# ---------------------------------------------------------------------------

def test_injury_claim_against_active_status_holds():
    issues = _check("Steele is rehabbing from Tommy John.")
    assert issues and all("Justin Steele" in i for i in issues)
    assert "2026-11-02" in issues[0] and "routine" in issues[0]


def test_on_il_backs_status_but_not_timeline_or_diagnosis():
    assert _check("Steele is on the 60-day IL.", date="2026-08-22") == []
    issues = _check("Steele (out until mid-2099)", date="2026-08-22")
    assert len(issues) == 1 and "does not show this return timeline or diagnosis" in issues[0]
    issues = _check("Steele is on the 15-day IL.", date="2026-08-22")
    assert len(issues) == 1 and "D60" in issues[0]


def test_activation_excuses_only_matching_il_status_wording():
    assert _check("- Daniel Palencia ACTIVATED from 60-day IL, returned to bullpen Friday.", date="2026-08-22") == []
    # Activation wording must not excuse a rehab or return claim on the same line.
    issues = _check("Steele was activated from the 60-day IL Nov 2 but is still rehabbing TJ and returns mid-2027.")
    assert any('"rehabbing" for Justin Steele' in i for i in issues)
    assert any("returns mid-2027" in i for i in issues)
    issues = _check("RETURNING MID-2027 (all came off the 60-day IL Nov 2): Steele, Horton")
    assert any("Justin Steele" in i for i in issues) and any("Cade Horton" in i for i in issues)
    # Wrong IL length.
    issues = _check("Steele was activated from the 15-day IL on Nov 2.")
    assert len(issues) == 1 and "15-day IL" in issues[0]


def test_negation_day_to_day_and_feed_backed_history_agree_with_the_feed():
    assert _check("Steele is not on the injured list.") == []
    assert _check("Pete Crow-Armstrong left with a hamstring strain and is day-to-day.") == []
    # Brown's IL transfer names "Neck strain": history the feed itself shows.
    assert _check("Ben Brown, who missed August with a neck strain, is throwing again.") == []
    issues = _check("Steele is not on the IL.", date="2026-08-22")
    assert len(issues) == 1 and "not on the IL" in issues[0]


def test_history_the_feed_cannot_show_needs_a_clearance():
    # Correct and cited, but "Tommy John surgery" is not in the transactions feed.
    issues = _check("Justin Steele, who missed 2026 after Tommy John surgery, is set to rejoin the club this spring.")
    assert len(issues) == 1 and "Tommy John" in issues[0] and "roster-clearances.json" in issues[0]


def test_on_il_diagnosis_and_rehab_backed_by_the_feed():
    # Aug 22: Brown is on the 60-day IL; his transfer names "Neck strain".
    assert _check("Ben Brown (neck strain) is on the 60-day IL.", date="2026-08-22") == []
    issues = _check("Ben Brown is recovering from elbow surgery.", date="2026-08-22")
    assert len(issues) == 1 and "elbow surgery" in issues[0]
    # Steele's rehab assignment is on file from Sep 2, not before.
    assert _check("Justin Steele is back in AAA rehab.", date="2026-09-05") == []
    issues = _check("Justin Steele is back in AAA rehab.", date="2026-08-22")
    assert len(issues) == 1 and "rehab" in issues[0]


def test_binding_does_not_cross_to_another_subject():
    assert _check("Assad faced Brandon Woodruff, who is returning from shoulder surgery.") == []
    assert _check("Assad faced Woodruff, who is rehabbing.") == []
    assert _check("The Cardinals left Busch Stadium after the rehab outing.") == []


def test_binding_covers_possessives_comma_lists_and_spaced_headings():
    issues = _check("Horton's rehab is on schedule.")
    assert len(issues) == 1 and "Cade Horton" in issues[0]
    issues = _check("Steele, Horton and Brown are out until mid-2027.")
    for name in ("Justin Steele", "Cade Horton", "Ben Brown"):
        assert any(name in i for i in issues), name
    copy = "\n".join(["### RETURNING MID-2027", "", "- Horton", "ACTIVE", "- Rogers"])
    issues = _check(copy)
    assert any("Cade Horton" in i for i in issues)
    assert not any("Trevor Rogers" in i for i in issues)


def test_out_until_and_parenthetical_bind_to_the_right_player():
    issues = _check("Rogers is the ace, Horton out until July 2027.")
    assert len(issues) == 1 and "Cade Horton" in issues[0]
    issues = _check("Assad (returning) and Horton (mid-2027).")
    assert len(issues) == 1 and "Cade Horton" in issues[0]


@pytest.mark.parametrize("copy, expected", [
    ("Horton is on IL.", "on IL"),
    ("Horton is out through November.", "out through November"),
    ("Steele (elbow) remains a question mark.", "(elbow)"),
    ("Steele won't pitch until June.", "won't pitch until June."),
    ("Horton (mid-2027)", "mid-2027"),
    ("Steele (TJ)", "TJ"),
    ("Brown is expected back mid-2027.", "back mid-2027"),
    ("Brown is targeting mid-2027.", "mid-2027"),
    ("RETURNING MID-2027", "RETURNING MID-2027"),
])
def test_injury_forms_are_extracted(copy, expected):
    assert expected.rstrip(".") in [p.rstrip(".") for p in _phrases(copy)]


def test_bare_first_half_heading_binds_rows():
    issues = _check("FIRST HALF\n- Horton")
    assert len(issues) == 1 and "Cade Horton" in issues[0]


@pytest.mark.parametrize("copy", [
    "Cabrera, acquired from Miami in late 2025, made 15 starts.",
    "TJ Friedl homered off Assad.",
    "Ben Brown pitched well in the first half of 2026.",
    "The CBA expires mid-2027.",
])
def test_bare_dates_and_names_are_not_injury_claims(copy):
    assert _phrases(copy) == []


def test_ambiguous_surname_is_unverifiable():
    issues = _check("Murray (TJ rehab) is out.")
    assert len(issues) == 1
    assert "ambiguous" in issues[0] and "Jayden Murray" in issues[0] and "BJ Murray Jr." in issues[0]


def test_latest_il_transaction_has_no_write_day_window():
    feed = _feed()
    api = roster_mod.RosterAPI(feed)
    # On 2026-02-15 nothing has happened in 2026 yet; the lookup walks back to 2025.
    tx = api.latest_il_transaction(STEELE, "2026-02-15")
    assert tx.date == "2025-11-06" and tx.is_activation
    years = [dict(urllib.parse.parse_qsl(urllib.parse.urlparse(u).query))["startDate"][:4] for u in feed.calls]
    assert years == ["2026", "2025"]
    tx = api.latest_il_transaction(STEELE, "2026-06-01")
    assert tx.date == "2026-03-25" and not tx.is_activation
    # No IL history: twelve seasons (2026 back to 2015) searched, then None.
    feed2 = _feed()
    assert roster_mod.RosterAPI(feed2).latest_il_transaction(ROGERS, "2026-11-28") is None
    starts = [dict(urllib.parse.parse_qsl(urllib.parse.urlparse(u).query))["startDate"] for u in feed2.calls]
    assert starts[0] == "2026-01-01" and starts[-1] == "2015-01-01" and len(starts) == 12


def test_transactions_failure_makes_injury_claim_unverifiable_and_is_cached():
    feed = FakeFeed({"2026-11-28": NOV_ROSTER}, fail_transactions=True)
    issues = _check("Steele (TJ rehab). Steele is rehabbing.", feed=feed)
    assert issues and all("Unverifiable. HOLD" in i for i in issues)
    tx_calls = [u for u in feed.calls if "transactions" in u]
    assert len(tx_calls) == 1  # the failure is cached for the run


# ---------------------------------------------------------------------------
# Rotation lists (F8, F9, F10)
# ---------------------------------------------------------------------------

def test_rotation_list_omission_is_a_finding():
    issues = _check("Projected rotation: Rogers + Assad + Ben Brown")
    assert len(issues) == 1
    assert "Edward Cabrera (15 GS)" in issues[0]


@pytest.mark.parametrize("copy", [
    "Rotation: Rogers/Assad/Horton",
    "Rotation: Rogers; Assad; Horton",
    "Rotation: Rogers + Assad; still need one more arm.",
    "Rotation: Rogers",
])
def test_rotation_list_forms_are_checked(copy):
    issues = _check(copy)
    assert any("leaves out" in i and "Edward Cabrera" in i for i in issues), issues


def test_parenthetical_mention_does_not_count_as_listed():
    issues = _check("Rotation: Rogers + Assad + Ben Brown (Cabrera to the bullpen)")
    assert any("leaves out" in i and "Edward Cabrera" in i for i in issues)


def test_rotation_membership_is_checked():
    issues = _check("Rotation: Rogers + Cabrera + Assad + Ben Brown + Pete Crow-Armstrong")
    assert len(issues) == 1 and "not a pitcher" in issues[0]
    issues = _check("Rotation: Rogers + Cabrera + Assad + Ben Brown + Murray")
    assert len(issues) == 1 and "Ambiguous" in issues[0]


def test_bulleted_rotation_under_an_intro_line():
    copy = "\n".join(["### Rotation", "- Trevor Rogers", "- Javier Assad", "- Edward Cabrera"])
    issues = _check(copy)
    assert len(issues) == 1 and "Ben Brown (8 GS)" in issues[0]


def test_story_header_and_metadata_are_not_a_rotation_list():
    # Shape of Cubs/cubs-content-2026-11-30/00-daily-brief.md Story 4.
    copy = "\n".join([
        "### STORY 4: Rotation Depth — Who Starts in April",
        "- **Type:** Analysis",
        "- **Tier:** 2",
        "- **Hook:** Rogers and Assad are set.",
    ])
    assert _check(copy) == []


def test_departed_and_need_lines_are_not_rotation_lists():
    assert _check("Rotation losses: Imanaga, Gausman, Rogers, Assad — all free agents.") == []
    assert _check("Cubs still need rotation help: Rogers and Assad are set.") == []
    copy = "\n".join([
        "- Expected to slot as the No. 4 or No. 5 in the 2027 rotation",
        "- Trevor Rogers passed his physical",
        "- Javier Assad is arbitration-eligible",
    ])
    assert _check(copy) == []


# ---------------------------------------------------------------------------
# Feed failure, payload validation, caching (F14, F15, F19, F21)
# ---------------------------------------------------------------------------

def _folder_with(files):
    folder = tempfile.mkdtemp()
    for name, text in files.items():
        with open(os.path.join(folder, name), "w", encoding="utf-8") as handle:
            handle.write(text)
    return folder


def test_network_failure_is_unverifiable_hold_with_the_same_detectors():
    def down(_url):
        raise OSError("statsapi unreachable")

    for copy in (NOV28_STORY3, "### Rotation\n1. Rogers\n2. Assad\n"):
        folder = _folder_with({"03-social-posts-x.md": copy})
        try:
            report = roster_mod.check_content_folder(folder, "2026-11-28", fetch=down)
        finally:
            shutil.rmtree(folder)
        assert report["blocking"] is True
        assert "unverifiable -> HOLD" in report["markdown"]
    folder = _folder_with({"03-social-posts-x.md": "The CBA expires mid-2027. Itoh's press conference is Tuesday.\n"})
    try:
        clear = roster_mod.check_content_folder(folder, "2026-11-28", fetch=down)
    finally:
        shutil.rmtree(folder)
    assert clear["blocking"] is False
    assert "HOLD" not in clear["markdown"]


def test_default_fetch_failure_through_urlopen_is_a_hold(monkeypatch):
    def refuse(*_args, **_kwargs):
        raise urllib.error.URLError("no route")

    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    folder = _folder_with({"03-social-posts-x.md": "That's SIX starters.\n"})
    try:
        report = roster_mod.check_content_folder(folder, "2026-11-28")
    finally:
        shutil.rmtree(folder)
    assert report["blocking"] is True and "unverifiable -> HOLD" in report["markdown"]


@pytest.mark.parametrize("payload", [
    {"roster": [{"person": "bad"}]},
    {"roster": [{"person": {"id": 1, "fullName": "X Y"}, "position": {}, "status": {}}]},
    {"roster": [{"person": {"id": 1, "fullName": "X Y"}, "position": {"abbreviation": "P"},
                 "status": {"code": "A"}}]},  # hydrate dropped: no stats on anyone
    {"roster": []},
    {"message": "error"},
])
def test_malformed_roster_is_unavailable(payload):
    with pytest.raises(roster_mod.RosterUnavailable):
        roster_mod.roster_from_payload(payload, "2026-11-28", 2026)


@pytest.mark.parametrize("bad", [{"transactions": 42}, {"transactions": [{"person": "x"}]}, {}])
def test_malformed_transactions_hold_the_claim(bad):
    feed = FakeFeed({"2026-11-28": NOV_ROSTER}, transactions={})
    original = feed.__call__

    def fetch(url):
        return bad if "transactions" in url else original(url)

    issues = _check("Steele (TJ rehab)", feed=fetch)
    assert len(issues) == 1 and "Unverifiable. HOLD" in issues[0]


def test_non_utf8_content_is_a_hold_not_a_crash():
    folder = tempfile.mkdtemp()
    try:
        with open(os.path.join(folder, "03-social-posts-x.md"), "wb") as handle:
            handle.write(b"\xff\xfe bad bytes")
        report = roster_mod.check_content_folder(folder, "2026-11-28", fetch=_feed())
    finally:
        shutil.rmtree(folder)
    assert report["blocking"] is True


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
    assert len(roster_mod.RosterAPI(feed).roster("2026-11-28").players) == 11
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


def test_season_helpers():
    from datetime import date

    assert roster_mod.stats_season(date(2026, 11, 28)) == 2026
    assert roster_mod.stats_season(date(2027, 3, 15)) == 2026
    assert roster_mod.stats_season(date(2027, 7, 1)) == 2027
    assert roster_mod.in_season(date(2026, 8, 22)) and not roster_mod.in_season(date(2026, 11, 28))
    assert roster_mod.reference_year(date(2026, 11, 28)) == 2027


# ---------------------------------------------------------------------------
# Folder handling: stale compiled JSON, clearances (F1, F11)
# ---------------------------------------------------------------------------

def _content_data(text):
    return json.dumps({"stories": [{"story_num": 3, "title": "2027 Rotation", "x_posts": [{"text": text}]}]})


def test_stale_content_data_is_skipped_and_fresh_is_checked():
    folder = _folder_with({"07-content-data.json": _content_data(NOV28_STORY3)})
    try:
        old = time.time() - 3600
        os.utime(os.path.join(folder, "07-content-data.json"), (old, old))
        with open(os.path.join(folder, "03-social-posts-x.md"), "w", encoding="utf-8") as handle:
            handle.write("Rotation: Rogers · Cabrera · Assad · Ben Brown\n")
        stale = roster_mod.check_content_folder(folder, "2026-11-28", fetch=_feed())
        assert stale["blocking"] is False and "older than the markdown" in stale["markdown"]
        os.utime(os.path.join(folder, "07-content-data.json"), None)
        fresh = roster_mod.check_content_folder(folder, "2026-11-28", fetch=_feed())
        assert fresh["blocking"] is True and "07-content-data.json story 3 post" in fresh["markdown"]
    finally:
        shutil.rmtree(folder)


ARTICLE = "https://www.yardbarker.com/mlb/articles/whats_the_cubs_plan_for_their_2027_starting_rotation/s1_17194_44605604"


def test_clearance_needs_a_source_cited_in_this_run_and_an_approver():
    copy = "Steele is set to rejoin the rotation; Horton (mid-2027) could follow.\n"
    clearance = {"clearances": [{"claim": "Horton (mid-2027)", "source": ARTICLE, "approved_by": "Steve",
                                 "reason": "article: Horton could work back as the season progresses"}]}
    folder = _folder_with({"03-social-posts-x.md": copy, roster_mod.CLEARANCE_FILE: json.dumps(clearance)})
    try:
        uncited = roster_mod.check_content_folder(folder, "2026-11-28", fetch=_feed())
        assert uncited["blocking"] is True and "not cited in this run" in uncited["markdown"]
        with open(os.path.join(folder, "01-research-notes.md"), "w", encoding="utf-8") as handle:
            handle.write(f"- Yardbarker: {ARTICLE}\n")
        cited = roster_mod.check_content_folder(folder, "2026-11-28", fetch=_feed())
        assert cited["blocking"] is False
        assert "cleared by Steve" in cited["markdown"]
        clearance["clearances"][0]["approved_by"] = ""
        with open(os.path.join(folder, roster_mod.CLEARANCE_FILE), "w", encoding="utf-8") as handle:
            json.dump(clearance, handle)
        unsigned = roster_mod.check_content_folder(folder, "2026-11-28", fetch=_feed())
        assert unsigned["blocking"] is True
    finally:
        shutil.rmtree(folder)


def _cleared_and_open(copy, claim):
    """Run the folder check with one cited, signed clearance; return (cleared, open) issue texts."""
    clearance = {"clearances": [{"claim": claim, "source": ARTICLE, "approved_by": "Steve"}]}
    folder = _folder_with({
        "03-social-posts-x.md": copy + "\n",
        "01-research-notes.md": f"- Yardbarker: {ARTICLE}\n",
        roster_mod.CLEARANCE_FILE: json.dumps(clearance),
    })
    try:
        report = roster_mod.check_content_folder(folder, "2026-11-28", fetch=_feed())
    finally:
        shutil.rmtree(folder)
    cleared = [line for line in report["markdown"].splitlines() if "cleared by Steve" in line]
    return cleared, report["issues"]


# Round 2 R2-H1 (clearance-scope). One clearance clears only the claim it quotes,
# never every other HOLD that shares its line. Expected counts are by hand.
@pytest.mark.parametrize("copy, claim, n_cleared, still_open", [
    # Verbatim Nov 28 recap line: clearing Horton's timeline must not clear Steele's
    # "TJ rehab", Brown's "first half", Itoh or the Cabrera omission (5 HOLDs -> 1 cleared).
    (NOV28_RECAP_LINE, "Horton (mid-2027)", 1,
     ['"TJ rehab" for Justin Steele', '"first half" for Ben Brown', 'names "Itoh"', "leaves out"]),
    # A count clearance on a line that also carries an injury claim.
    ("That's SIX starters. Steele (TJ rehab).", "That's SIX starters", 1, ['"TJ rehab" for Justin Steele']),
    # Nov 27 inline list: clearing Horton does not clear the Cabrera/Brown omission.
    ("Rotation: Rogers + Assad + Horton (mid-2027)", "Horton (mid-2027)", 1, ["leaves out"]),
    # Nov 28 heading block: a bare heading quote names no player and clears nothing.
    (NOV28_STORY3, "RETURNING MID-2027", 0, ['"RETURNING MID-2027" for Justin Steele',
                                             '"RETURNING MID-2027" for Cade Horton',
                                             '"RETURNING MID-2027" for Ben Brown']),
])
def test_clearance_clears_only_the_claim_it_quotes(copy, claim, n_cleared, still_open):
    cleared, open_issues = _cleared_and_open(copy, claim)
    assert len(cleared) == n_cleared, cleared
    for needle in still_open:
        assert any(needle in i for i in open_issues), (needle, open_issues)


def test_clearance_that_quotes_the_claim_still_clears_it():
    # Earlier-round positives keep working: the departed count, a whole rotation list,
    # and a heading block quoted with its rows (3 players, one quote).
    cleared, open_issues = _cleared_and_open(
        NOV27_STORY4, "FIVE STARTERS from the 2026 Cubs rotation — Imanaga, Gausman, Peterson, Boyd, Holmes")
    assert len(cleared) == 1 and open_issues == []
    cleared, open_issues = _cleared_and_open("Rotation: Rogers + Assad + Ben Brown", "Rotation: Rogers + Assad + Ben Brown")
    assert len(cleared) == 1 and open_issues == []
    cleared, _ = _cleared_and_open("RETURNING MID-2027\n▸ Steele · Horton · Ben Brown",
                                   "RETURNING MID-2027 ▸ Steele · Horton · Ben Brown")
    assert len(cleared) == 3


def test_cli_exits_2_on_content_data(monkeypatch, capsys):
    folder = _folder_with({"07-content-data.json": _content_data(NOV28_STORY3)})
    try:
        monkeypatch.setattr(roster_mod, "http_get_json", _feed())
        code = roster_mod.main(["--date", "2026-11-28", "--check", folder])
    finally:
        shutil.rmtree(folder)
    out = capsys.readouterr().out
    assert code == 2
    assert "07-content-data.json story 3 post" in out and "**Result: HOLD.**" in out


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
    assert {"RETURNING MID-2027", "TJ rehab", "mid-2027", "first half"} <= {c["value"] for c in injuries}

    claims = []
    patterns.extract_niche_claims(NOV27_STORY5, claims, "5")
    assert [c["value"] for c in claims if c["type"] == "Roster count"] == ["TWO starters"]
    assert "mid-2027" in {c["value"] for c in claims if c["type"] == "Injury/Return"}


# ---------------------------------------------------------------------------
# verify-facts.py wiring (subprocess: verify-facts re-wraps stdout on Windows)
# ---------------------------------------------------------------------------

BOOTSTRAP = textwrap.dedent("""
    import io, json, runpy, sys, urllib.parse, urllib.request
    fixtures = json.load(open(sys.argv[1], encoding="utf-8"))
    mode = sys.argv[2]

    class Resp(io.BytesIO):
        def __enter__(self):
            return self
        def __exit__(self, *exc):
            self.close()

    def fake_urlopen(request, timeout=None):
        url = request.full_url if hasattr(request, "full_url") else request
        parsed = urllib.parse.urlparse(url)
        query = dict(urllib.parse.parse_qsl(parsed.query))
        if parsed.path.endswith("/roster"):
            body = fixtures["roster"]
        elif parsed.path.endswith("/transactions"):
            key = query["playerId"] + ":" + query["startDate"][:4]
            body = {"transactions": fixtures["transactions"].get(key, [])}
        elif parsed.path.endswith("/schedule"):
            body = {"dates": []}
        else:
            raise RuntimeError("unexpected URL " + url)
        return Resp(json.dumps(body).encode("utf-8"))

    urllib.request.urlopen = fake_urlopen
    script = sys.argv[3]
    if mode == "loader":
        import importlib.util
        spec = importlib.util.spec_from_file_location("vf", script)
        vf = importlib.util.module_from_spec(spec)
        sys.modules["vf"] = vf
        spec.loader.exec_module(vf)
        print("ROSTER", callable(vf.load_official_roster_checker(sys.argv[4])))
        print("EMPTY", vf.load_official_roster_checker(sys.argv[5]))
        print("CRASH", vf.run_official_checker(lambda f, d: 1 / 0, "Official MLB Roster", "x", "2026-11-28")["blocking"])
    else:
        sys.argv = ["verify-facts.py", "--niche", "Cubs", "2026-11-28", "--facts"]
        runpy.run_path(script, run_name="__main__")
""")


def _fixture_file(root):
    tx = {f"{pid}:{year}": rows for (pid, year), rows in TRANSACTIONS.items()}
    path = os.path.join(root, "fixtures.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump({"roster": NOV_ROSTER, "transactions": tx}, handle)
    boot = os.path.join(root, "boot.py")
    with open(boot, "w", encoding="utf-8") as handle:
        handle.write(BOOTSTRAP)
    return path, boot


def _run(args):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run([sys.executable, *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env, timeout=120)


def test_verify_facts_loads_roster_checker_only_for_niches_that_have_it():
    root = tempfile.mkdtemp()
    try:
        fixtures, boot = _fixture_file(root)
        empty = os.path.join(root, "empty")
        os.makedirs(empty)
        script = os.path.join(HERE, "..", "_engine", "scripts", "verify-facts.py")
        result = _run([boot, fixtures, "loader", script, HERE, empty])
    finally:
        shutil.rmtree(root)
    assert "ROSTER True" in result.stdout, result.stdout + result.stderr
    assert "EMPTY None" in result.stdout
    assert "CRASH True" in result.stdout


def test_verify_facts_fails_on_a_roster_finding():
    """End to end: verify-facts exits 2 and logs the roster section, like a schedule finding."""
    root = tempfile.mkdtemp()
    try:
        fixtures, boot = _fixture_file(root)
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
        result = _run([boot, fixtures, "main", os.path.join(root, "_engine", "scripts", "verify-facts.py")])
        with open(os.path.join(folder, "06-fact-check-log.md"), encoding="utf-8") as handle:
            log = handle.read()
    finally:
        shutil.rmtree(root)
    assert result.returncode == 2, result.stdout + result.stderr
    assert "## Official MLB Roster (2026-11-28)" in log
    assert "**Result: HOLD.**" in log
    assert "Roster count" in log and "Injury/Return" in log
