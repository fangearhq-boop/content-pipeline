#!/usr/bin/env python3
"""Official Cubs 40-man roster, IL status and rotation facts for the brief.

Roster, rotation, starter-count, injury and return claims come from the MLB
Stats API (public, no key), or from an article cited in this run's research.
They never come from story-history.md, an earlier brief, prior research, or
memory. On Nov 27 and Nov 28, 2026 posts said "TWO starters for Opening Day",
"That's SIX starters" and "Steele (TJ rehab)" because stale story-history
lines overrode the sources. The 40-man showed Steele activated from the
60-day IL on 2026-11-02, the run's cited Nov 23 article said he "is set to
rejoin the club this spring", and Edward Cabrera (15 starts in 2026) was left
out of every rotation list. (Horton's and Brown's return timelines are not
something the feed can confirm or refute: an offseason 60-day activation is
routine. Those need this run's cited article.)

Research:

    python Cubs/mlb_roster.py --date YYYY-MM-DD

Fact-check (also invoked by ``verify-facts.py`` for the Cubs niche):

    python Cubs/mlb_roster.py --date YYYY-MM-DD --check Cubs/cubs-content-YYYY-MM-DD

Exit 2 means a roster claim disagrees with the league feed, or cannot be
computed from it (HOLD). There is no "soften the wording" outcome. A HOLD on a
claim backed by an article cited in this run is cleared only by a human entry
in ``<content folder>/roster-clearances.json`` (see CLEARANCE_FILE).

Endpoints (GET only; shapes read live on 2026-11-30):
- 40-man: /api/v1/teams/112/roster?rosterType=40Man&date=D
  &hydrate=person(stats(type=season,season=S,group=pitching))
  fields used: roster[].person.{id,fullName,firstName,lastName,useName,
  useLastName,stats[].splits[].stat.gamesStarted}, roster[].position.{abbreviation,
  type}, roster[].status.{code,description} (A active; D7/D10/D15/D60 IL;
  RM reassigned to minors; NYR not yet reported)
- transactions: /api/v1/transactions?playerId=P&startDate=..&endDate=..
  fields used: transactions[].{date,effectiveDate,description,person.id};
  a season with none returns {"transactions": []}
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import date as date_cls

TEAM_ID = 112
API_ROOT = "https://statsapi.mlb.com/api/v1"
ROSTER_URL = API_ROOT + "/teams/{team}/roster"
TRANSACTIONS_URL = API_ROOT + "/transactions"
USER_AGENT = "CubsContentPipeline/1.0 (roster check)"

# A pitcher with this many starts in the stats season is an established
# starter. The backed starter count is how many of them are on the 40-man
# with Active status on the content date. Off the IL is not "healthy".
ESTABLISHED_STARTS = 5
# Latest IL transaction lookup walks back one season at a time with no
# write-day window. Twelve seasons is the documented bound; a player whose
# only IL history is older reads as "none found" and his claim HOLDs.
IL_LOOKBACK_SEASONS = 12

# Human sign-off for a claim backed by an article cited in this run:
# {"clearances": [{"claim": "<text as it appears in the copy>",
#                  "source": "https://... (must appear in 00-research.md or
#                             01-research-notes.md of this run)",
#                  "approved_by": "<the human who checked it>",
#                  "reason": "..."}]}
# The pipeline model never writes this file. It is not publishable copy.
# An entry clears only the issue whose anchors it quotes (phrase + player name,
# count phrase, or every listed entry), never every issue on the same line.
CLEARANCE_FILE = "roster-clearances.json"
RESEARCH_FILES = ("00-research.md", "01-research-notes.md")

# Publishable copy. The fact-check log quotes this copy; scanning it would flag
# the record of a bad claim instead of the claim. Same list as mlb_schedule.py.
PUBLISHABLE_FILES = (
    "00-daily-brief.md",
    "00-research.md",
    "01-research-notes.md",
    "02-story-analysis.md",
    "03-social-posts-x.md",
    "04-social-posts-facebook.md",
)
CONTENT_DATA = "07-content-data.json"

# ---------------------------------------------------------------------------
# Patterns
# ---------------------------------------------------------------------------

NUMBER_WORDS = {
    "zero": 0, "no": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
    "twelve": 12, "half a dozen": 6, "a dozen": 12,
}
_NUM = (
    r"half\s+a\s+dozen|a\s+dozen|\d{1,2}|"
    + "|".join(w for w in sorted(NUMBER_WORDS, key=len, reverse=True) if " " not in w)
)
_FILLER = r"(?P<filler>(?:[A-Za-z][\w'’\-]*,?\s+){0,4}?)"
COUNT_RE = re.compile(
    rf"(?<![\w$#.\-/])(?P<num>{_NUM})"
    rf"(?P<range>\s*(?:-|–|or|to)\s*(?:{_NUM}))?"
    rf"(?:\s+|-)" + _FILLER +
    r"(?P<noun>starting\s+pitchers?|starters?|SPs?)\b",
    re.IGNORECASE,
)
# "Assad is the only arm", "the lone healthy starter".
ONLY_RE = re.compile(
    r"\b(?:only|lone|sole)\s+(?P<filler>(?:[A-Za-z][\w'’\-]*,?\s+){0,3}?)"
    r"(?:arm|starter|starting\s+pitcher|SP)\b(?!\s*(?:to|who|in)\b)",
    re.IGNORECASE,
)
# Filler words that make the number something other than the current staff.
COUNT_FILLER_STOP = {
    "of", "the", "a", "an", "to", "for", "in", "and", "or", "with", "from",
    "his", "their", "our", "more", "additional", "new", "other", "former",
    "fa", "free-agent", "free", "agent", "potential", "possible", "target",
    "targeted", "signed", "added", "acquired", "different", "top", "best",
    "remaining", "available", "market", "opposing", "rival",
}
COUNT_PREFIX_SKIP_RE = re.compile(
    r"(?:\b(?:need|needs|needed|needing|add|adds|adding|sign|signs|signing|acquire|"
    r"acquiring|land|landing|target|targets|targeting|want|wants|another|top|"
    r"at\s+least|at\s+most|up\s+to|expected\s+to\s+add|look(?:ing)?\s+for|used|"
    r"Game)\s+|(?:No\.|#)\s*)$",
    re.IGNORECASE,
)
COUNT_SENTENCE_SKIP_RE = re.compile(
    r"\b(?:market|free[\s\-]agent\s+(?:class|market|list)|used|different|faced|met|"
    r"opposing|matchup|signed\s+beyond|under\s+contract\s+(?:through|beyond))\b",
    re.IGNORECASE,
)
# Health or a future projection cannot be computed from a 40-man snapshot.
PROJECTION_RE = re.compile(
    r"\b(?:healthy|health|opening\s+day|confirmed|reliable|locked|ready|projected|"
    r"projection|next\s+(?:season|year)|for\s+20\d\d|in\s+20\d\d|20\d\d\s+rotation|"
    r"viable|legit\w*|proven)\b",
    re.IGNORECASE,
)
DEPARTED_RE = re.compile(
    r"\b(?:elsewhere|gone|departed|departures?|lost|losses|leaving|walked|exodus|"
    r"(?:have|has|had|who)\s+left|left\s+(?:for|in|via|as)|"
    r"free\s+agen\w*|signed\s+with|playing\s+for|traded)\b|\(FA\)",
    re.IGNORECASE,
)
NEED_RE = re.compile(
    r"\b(?:need|needs|still\s+need|target|targets|shopping|wish\s*list|wants?)\b",
    re.IGNORECASE,
)
OTHER_CLUB_RE = re.compile(
    r"\b(?:Diamondbacks|D-backs|Braves|Orioles|Red\s+Sox|White\s+Sox|Reds|Guardians|"
    r"Rockies|Tigers|Astros|Royals|Angels|Dodgers|Marlins|Brewers|Twins|Mets|Yankees|"
    r"Athletics|A's|Phillies|Pirates|Padres|Giants|Mariners|Cardinals|Rays|Rangers|"
    r"Blue\s+Jays|Nationals)\b"
)
CUBS_RE = re.compile(r"\b(?:Cubs|Hoyer|Counsell|Wrigley)\b", re.IGNORECASE)
YEAR_RE = re.compile(r"\b(20\d\d)\b")

# Injury / return wording, in three kinds. Status wording ("on the 60-day IL")
# is what the feed can back. Timelines and diagnoses need this run's article.
_MONTHS = r"jan\w*|feb\w*|mar\w*|apr\w*|may|jun\w*|jul\w*|aug\w*|sep\w*|oct\w*|nov\w*|dec\w*"
STATUS_RE = re.compile(
    r"\b(?:(?:on|to|off)\s+(?:the\s+)?(?:\d{1,2}-day\s+)?(?:IL|injured\s+list)"
    r"|\d{1,2}-day\s+(?:IL|injured\s+list)|injured\s+list|sidelined|shelved|"
    r"injured|day-to-day|rehab\s+(?:assignment|start|outing)s?)\b",
    re.IGNORECASE,
)
TIMELINE_RE = re.compile(
    r"\b(?:return(?:s|ing|ed)?\s+(?:in\s+|by\s+|around\s+)?(?:mid|early|late)[\s\-]?\d{4}"
    r"|back\s+(?:in\s+|by\s+|around\s+)?(?:mid|early|late)[\s\-]?\d{4}"
    r"|out\s+(?:until|through|till|for)\s+(?:the\s+)?(?:season|year|\d{4}|mid|early|late|"
    rf"opening\s+day|spring|all-star|{_MONTHS})"
    r"|won['’]?t\s+(?:pitch|return|be\s+(?:back|ready))\s+(?:until|before|for|by)\b[^.;\n]{0,30}"
    r"|(?:not|isn['’]?t)\s+(?:be\s+)?ready\s+(?:for|until|by)\s+[^.;\n]{0,30}"
    r"|season[\s\-]ending)",
    re.IGNORECASE,
)
DIAG_RE = re.compile(
    r"\b(?:t\.?j\.?s?\s+(?:rehab|recovery|surgery)|tommy\s+john(?:\s+(?:rehab|recovery|surgery))?"
    r"|(?:ucl|elbow|shoulder|spine|spinal|cervical|back|hamstring|oblique|neck|forearm|knee|"
    r"hip|lat|groin|calf|finger|wrist|ankle)\s+(?:surgery|rehab|recovery|injury|strain|"
    r"revision|soreness|inflammation|tightness|fracture|sprain)"
    r"|surgery|rehabb?ing|rehab|recovering)\b",
    re.IGNORECASE,
)
# Only an injury/return claim in context: "Horton (mid-2027)", "Steele (TJ)",
# "RETURNING MID-2027", "back mid-2027", "(elbow)". Bare "late 2025"
# ("acquired in late 2025") or "TJ" (a first name) is not.
WEAK_INJURY_RE = re.compile(
    r"\b(?:(?:mid|early|late)[\s\-]\d{4}|(?:first|second)\s+half|TJS?)\b"
    r"|\((?:left\s+|right\s+)?(?:elbow|shoulder|neck|spine|knee|hamstring|oblique|"
    r"forearm|UCL|back|hip|groin|calf|lat)\)",
    re.IGNORECASE,
)
RETURN_CONTEXT_RE = re.compile(
    r"\b(?:return\w*|back|out|miss\w*|until|till|through|target\w*|expected|"
    r"timeline|recover\w*|sidelined|rehab\w*|healthy|ready)\W+(?:\w+\W+){0,3}$",
    re.IGNORECASE,
)
# Past-tense background right before the phrase: "missed 2026 after Tommy John
# surgery", "was placed on the 60-day IL". Words may not cross a comma, so
# "was activated, but is out until mid-2027" is not history.
HISTORY_CUE_RE = re.compile(
    r"(?:\b(?:missed|had|underwent|recovered\s+from|returned\s+from|came\s+back\s+from|"
    r"was|were|spent)\b(?:\s+[\w'’\-]+){0,4}|\b(?:after|following)(?:\s+[\w'’\-]+)?)\s*$",
    re.IGNORECASE,
)
NEGATION_RE = re.compile(
    r"\b(?:not|no\s+longer|never|isn['’]?t|aren['’]?t|wasn['’]?t)\s+(?:\w+\s+){0,2}$",
    re.IGNORECASE,
)
ACTIVATION_RE = re.compile(
    r"\b(?:activated|activation|reinstated|came\s+off|returned\s+from|back\s+from)\b",
    re.IGNORECASE,
)
DAY_TO_DAY_RE = re.compile(r"\bday-to-day\b", re.IGNORECASE)
IL_TX_RE = re.compile(r"injured list", re.IGNORECASE)
IL_OFF_RE = re.compile(r"\b(?:activated|reinstated)\b", re.IGNORECASE)
IL_DAYS_RE = re.compile(r"(\d{1,2})-day", re.IGNORECASE)
ROTATION_RE = re.compile(r"\brotation\b", re.IGNORECASE)
STORY_HEADER_RE = re.compile(r"^\s*#{1,6}\s*STOR(?:Y|IES)\s+\d", re.IGNORECASE)
LIST_ITEM_RE = re.compile(r"^\s*(?:[▸•·*\-–>]|\d{1,2}[.)])\s*")
ENTRY_SPLIT_RE = re.compile(r"\s*(?:[+·,;|&/▸•]|\band\b|\bor\b|\s[-–—]\s)\s*")
NAME_TOKEN_RE = re.compile(r"[A-Z][\w'’.\-]*(?:\s+[A-Z][\w'’.\-]*){0,2}")
METADATA_LABELS = {
    "type", "tier", "hook", "angle", "posting", "source", "sources", "status", "story",
    "summary", "note", "notes", "why", "format", "content", "priority", "time", "slot",
    "window", "result", "verdict", "new", "follow-up", "context", "query", "claim",
}
VENUE_AFTER_RE = re.compile(r"^\s+(?:Stadium|Field|Park|Arena|Center|Centre)\b")


class RosterUnavailable(OSError):
    """The league feed could not be read or was malformed. Claims HOLD."""


# ---------------------------------------------------------------------------
# Feed model
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Player:
    person_id: int
    full_name: str
    first_name: str
    last_name: str
    position: str
    position_type: str
    status_code: str
    status_desc: str
    games_started: int | None

    @property
    def is_pitcher(self) -> bool:
        return self.position == "P" or self.position_type == "Pitcher" or self.position == "TWP"

    @property
    def on_il(self) -> bool:
        # D7 / D10 / D15 / D60 are injured-list codes on the 40-man feed.
        return bool(re.fullmatch(r"D\d{1,2}", self.status_code or ""))

    @property
    def active(self) -> bool:
        return self.status_code == "A"

    def label(self) -> str:
        gs = "n/a" if self.games_started is None else str(self.games_started)
        return f"{self.full_name} ({self.status_desc or self.status_code}, {gs} GS)"


@dataclass(frozen=True)
class ILTransaction:
    date: str
    description: str

    @property
    def is_activation(self) -> bool:
        return bool(IL_OFF_RE.search(self.description))


@dataclass(frozen=True)
class ILRecord:
    """What the transactions feed says about a player's latest IL stint."""
    latest: ILTransaction | None          # newest IL placement/transfer/activation
    placement: ILTransaction | None       # newest placement/transfer (names the injury)
    rehab_assignment: bool                # a rehab assignment after that placement


@dataclass
class Roster:
    as_of: str
    stats_season: int
    players: list[Player] = field(default_factory=list)

    @property
    def in_season(self) -> bool:
        return in_season(_parse_date(self.as_of))

    def pitchers(self) -> list[Player]:
        return [p for p in self.players if p.is_pitcher]

    def established_starters(self) -> list[Player]:
        """40-man pitchers with ESTABLISHED_STARTS+ starts in the stats season."""
        found = [
            p for p in self.pitchers()
            if p.games_started is not None and p.games_started >= ESTABLISHED_STARTS
        ]
        return sorted(found, key=lambda p: (-(p.games_started or 0), p.full_name))

    def available_starters(self) -> list[Player]:
        """Established starters with Active status (not IL, not optioned). The count."""
        return [p for p in self.established_starters() if p.active]


def in_season(on: date_cls) -> bool:
    """April through September. Rotations change weekly and season-to-date
    starts lag, so counts and omissions cannot be computed from the feed then."""
    return 4 <= on.month <= 9


def stats_season(on: date_cls) -> int:
    """Most recent season with a meaningful starts total on ``on``."""
    return on.year if on.month >= 6 else on.year - 1


def reference_year(on: date_cls) -> int:
    """The season copy is about: next year in Oct-Dec, this year otherwise."""
    return on.year + 1 if on.month >= 10 else on.year


def _parse_date(date_str: str) -> date_cls:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str or ""):
        raise ValueError(f"date must be YYYY-MM-DD, got {date_str!r}")
    return date_cls.fromisoformat(date_str)


def http_get_json(url: str, timeout: float = 20.0) -> dict:
    """GET public Stats API JSON. No auth, no writes."""
    if not url.startswith(API_ROOT + "/"):
        raise ValueError(f"refusing non-Stats-API URL {url!r}")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8")
    except (urllib.error.URLError, TimeoutError, ConnectionError, UnicodeDecodeError) as exc:
        raise RosterUnavailable(f"Stats API request failed: {exc}") from exc
    try:
        return json.loads(body)
    except json.JSONDecodeError as exc:
        raise RosterUnavailable(f"Stats API returned non-JSON: {exc}") from exc


def roster_url(date_str: str, season: int, team_id: int = TEAM_ID) -> str:
    query = urllib.parse.urlencode({
        "rosterType": "40Man",
        "date": date_str,
        "hydrate": f"person(stats(type=season,season={season},group=pitching))",
    })
    return ROSTER_URL.format(team=team_id) + "?" + query


def transactions_url(person_id: int, start: str, end: str) -> str:
    query = urllib.parse.urlencode({
        "playerId": person_id,
        "startDate": start,
        "endDate": end,
    })
    return TRANSACTIONS_URL + "?" + query


def _games_started(person: dict) -> int | None:
    """Season gamesStarted from the hydrated person. Total split wins over team splits."""
    splits: list[dict] = []
    blocks = person.get("stats")
    if not isinstance(blocks, list):
        return None
    for block in blocks:
        if isinstance(block, dict) and isinstance(block.get("splits"), list):
            splits.extend(s for s in block["splits"] if isinstance(s, dict))
    if not splits:
        return None
    totals = [s for s in splits if "team" not in s]
    chosen = totals or splits
    values = []
    for split in chosen:
        stat = split.get("stat")
        value = stat.get("gamesStarted") if isinstance(stat, dict) else None
        if isinstance(value, int):
            values.append(value)
    if not values:
        return None
    return max(values) if totals else sum(values)


def roster_from_payload(payload: dict, as_of: str, season: int) -> Roster:
    """Strict parse. Any malformed entry makes the whole roster unavailable."""
    if not isinstance(payload, dict) or not isinstance(payload.get("roster"), list):
        raise RosterUnavailable("40-man payload had no roster list")
    players: list[Player] = []
    hydrated = False
    for entry in payload["roster"]:
        if not isinstance(entry, dict):
            raise RosterUnavailable("40-man entry is not an object")
        person, position, status = entry.get("person"), entry.get("position"), entry.get("status")
        if not isinstance(person, dict) or not isinstance(position, dict) or not isinstance(status, dict):
            raise RosterUnavailable("40-man entry is missing person, position or status")
        pid, full = person.get("id"), person.get("fullName")
        code = status.get("code")
        if not isinstance(pid, int) or not isinstance(full, str) or not full.strip():
            raise RosterUnavailable("40-man entry has no person id or name")
        if not isinstance(code, str) or not code:
            raise RosterUnavailable(f"40-man entry for {full} has no status code")
        if "stats" in person:
            hydrated = True
        first = person.get("useName") or person.get("firstName") or full.split()[0]
        last = person.get("useLastName") or person.get("lastName") or full.split()[-1]
        players.append(Player(
            person_id=pid,
            full_name=full,
            first_name=str(first),
            last_name=str(last),
            position=str(position.get("abbreviation") or ""),
            position_type=str(position.get("type") or ""),
            status_code=code,
            status_desc=str(status.get("description") or ""),
            games_started=_games_started(person),
        ))
    if not players:
        raise RosterUnavailable("40-man payload was empty")
    if not hydrated:
        raise RosterUnavailable("40-man payload has no season stats (hydrate missing); starts unknown")
    return Roster(as_of=as_of, stats_season=season, players=players)


class RosterAPI:
    """Stats API reads with a per-run cache (failures cached too). ``fetch(url) -> dict``."""

    def __init__(self, fetch=None):
        self._fetch = fetch or http_get_json
        self._cache: dict[str, dict] = {}
        self._failed: dict[str, str] = {}

    def get(self, url: str) -> dict:
        if url in self._failed:
            raise RosterUnavailable(self._failed[url])
        if url not in self._cache:
            try:
                payload = self._fetch(url)
                if not isinstance(payload, dict):
                    raise RosterUnavailable(f"non-object JSON from {url}")
            except (OSError, ValueError) as exc:
                self._failed[url] = str(exc)
                raise RosterUnavailable(str(exc)) from exc
            self._cache[url] = payload
        return self._cache[url]

    def roster(self, date_str: str) -> Roster:
        season = stats_season(_parse_date(date_str))
        return roster_from_payload(self.get(roster_url(date_str, season)), date_str, season)

    def il_record(self, person_id: int, date_str: str) -> ILRecord:
        """Latest IL stint on or before ``date_str``.

        Walks back one season at a time (no write-day window) until it finds the
        latest IL placement or transfer, noting the newest IL line overall and any
        rehab assignment after that placement.
        """
        end = _parse_date(date_str)
        latest: ILTransaction | None = None
        rehab = False
        for year in range(end.year, end.year - IL_LOOKBACK_SEASONS, -1):
            stop = date_str if year == end.year else f"{year}-12-31"
            payload = self.get(transactions_url(person_id, f"{year}-01-01", stop))
            rows = payload.get("transactions")
            if not isinstance(rows, list):
                raise RosterUnavailable(f"transactions payload for {person_id} in {year} is not a list")
            found: list[tuple[str, int, str]] = []
            for index, tx in enumerate(rows):
                if not isinstance(tx, dict) or not isinstance(tx.get("person"), dict):
                    raise RosterUnavailable(f"malformed transaction for {person_id} in {year}")
                if tx["person"].get("id") != person_id:
                    continue
                text = tx.get("description")
                if not isinstance(text, str):
                    continue
                when = str(tx.get("effectiveDate") or tx.get("date") or "")
                if when and when > date_str:
                    continue
                found.append((when, index, text))
            # Newest first; same-day ties keep feed order (last wins).
            for when, _index, text in sorted(found, reverse=True):
                if IL_TX_RE.search(text):
                    tx = ILTransaction(date=when, description=text)
                    if latest is None:
                        latest = tx
                    if not tx.is_activation:
                        return ILRecord(latest, tx, rehab)
                elif re.search(r"rehab assignment", text, re.IGNORECASE):
                    rehab = True
        return ILRecord(latest, None, rehab)

    def latest_il_transaction(self, person_id: int, date_str: str) -> ILTransaction | None:
        """Latest IL placement/transfer/activation on or before ``date_str``."""
        return self.il_record(person_id, date_str).latest


# ---------------------------------------------------------------------------
# Copy parsing
# ---------------------------------------------------------------------------

def _clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    return text.replace("**", "").replace("__", "")


def _line_bounds(text: str, index: int) -> tuple[int, int]:
    start = text.rfind("\n", 0, index) + 1
    end = text.find("\n", index)
    return start, (len(text) if end < 0 else end)


def _is_abbrev_dot(text: str, cursor: int) -> bool:
    if text[cursor] != ".":
        return False
    before = text[max(0, cursor - 3):cursor]
    after = text[cursor + 1:cursor + 2]
    # "No. 4", "Jr.", "vs.", "2.90"
    return bool(re.search(r"(?:No|Jr|Sr|vs|St|Dr|Mr)$", before)) or after.isdigit()


def _sentence_bounds(text: str, index: int) -> tuple[int, int]:
    start = 0
    for cursor in range(index - 1, -1, -1):
        if text[cursor] in ".!?\n" and not _is_abbrev_dot(text, cursor):
            start = cursor + 1
            break
    end = len(text)
    for cursor in range(index, len(text)):
        if text[cursor] in ".!?\n" and not _is_abbrev_dot(text, cursor):
            end = cursor + 1
            break
    return start, end


@dataclass(frozen=True)
class NameHit:
    start: int
    end: int
    players: tuple[Player, ...]  # more than one = ambiguous bare surname

    @property
    def text_label(self) -> str:
        return " / ".join(p.full_name for p in self.players)


def find_names(text: str, players: list[Player]) -> list[NameHit]:
    """Roster names in ``text``. Full names first, then bare surnames.

    Matches as written (Title case) or all caps, with an optional possessive.
    A surname followed by Stadium/Field/Park is a place ("Busch Stadium").
    A surname shared by two 40-man players is one ambiguous hit.
    """
    hits: list[NameHit] = []
    taken = [False] * len(text)

    def claim(start: int, end: int) -> bool:
        if any(taken[start:end]) or VENUE_AFTER_RE.match(text[end:end + 12]):
            return False
        for i in range(start, end):
            taken[i] = True
        return True

    def pattern(variant: str) -> re.Pattern:
        return re.compile(rf"(?<![\w’'.]){re.escape(variant)}(?=(?:['’]s)?(?!\w))")

    full_forms: list[tuple[str, Player]] = []
    for player in players:
        for form in {player.full_name, f"{player.first_name} {player.last_name}"}:
            full_forms.append((form, player))
    full_forms.sort(key=lambda item: len(item[0]), reverse=True)
    for form, player in full_forms:
        for variant in {form, form.upper()}:
            for match in pattern(variant).finditer(text):
                if claim(match.start(), match.end()):
                    hits.append(NameHit(match.start(), match.end(), (player,)))

    by_last: dict[str, list[Player]] = {}
    for player in players:
        by_last.setdefault(player.last_name, []).append(player)
    for last, group in sorted(by_last.items(), key=lambda item: len(item[0]), reverse=True):
        for variant in {last, last.upper()}:
            for match in pattern(variant).finditer(text):
                if claim(match.start(), match.end()):
                    hits.append(NameHit(match.start(), match.end(), tuple(group)))
    hits.sort(key=lambda hit: hit.start)
    return hits


# --- counts ----------------------------------------------------------------

@dataclass(frozen=True)
class CountClaim:
    label: str
    snippet: str
    value: int | None          # None = a range ("four or five")
    kind: str                  # "staff" | "projection" | "departed" | "range"
    phrase: str = ""


def _years_all_past(sentence: str, ref_year: int | None) -> bool:
    years = [int(y) for y in YEAR_RE.findall(sentence)]
    return bool(ref_year and years and all(y < ref_year for y in years))


def count_claims(label: str, text: str, ref_year: int | None = None) -> list[CountClaim]:
    """Starter counts in copy, classified. Not-a-staff-count forms are skipped."""
    text = _clean(text)
    claims: list[CountClaim] = []

    def classify(match, value, ranged, is_only=False):
        filler = [w.lower().strip(",") for w in match.group("filler").split()]
        if any(w in COUNT_FILLER_STOP for w in filler):
            return
        prefix = text[max(0, match.start() - 40):match.start()]
        if not is_only and COUNT_PREFIX_SKIP_RE.search(prefix):
            return
        s_start, s_end = _sentence_bounds(text, match.start())
        sentence = text[s_start:s_end]
        if OTHER_CLUB_RE.search(sentence) and not CUBS_RE.search(sentence):
            return
        departed = bool(DEPARTED_RE.search(sentence))
        if not departed and (COUNT_SENTENCE_SKIP_RE.search(sentence) or _years_all_past(sentence, ref_year)):
            return
        snippet = re.sub(r"\s+", " ", sentence).strip()[:200]
        if departed:
            kind = "departed"
        elif ranged:
            kind = "range"
        elif PROJECTION_RE.search(sentence):
            kind = "projection"
        else:
            kind = "staff"
        claims.append(CountClaim(label, snippet, value, kind, match.group(0)))

    for match in COUNT_RE.finditer(text):
        raw = re.sub(r"\s+", " ", match.group("num").lower())
        value = int(raw) if raw.isdigit() else NUMBER_WORDS[raw]
        noun = match.group("noun").lower()
        plural = noun.endswith("s") and noun != "sp"
        hyphenated = text[match.end("num"):match.end("num") + 1] == "-" and not match.group("range")
        if not plural and not hyphenated:
            # "one starter the Cubs trust", "the Game 1 starter": not a count.
            # "only one starter" is caught by ONLY_RE.
            continue
        classify(match, None if match.group("range") else value, bool(match.group("range")))
    for match in ONLY_RE.finditer(text):
        classify(match, 1, False, is_only=True)
    return claims


# --- injuries --------------------------------------------------------------

@dataclass(frozen=True)
class Phrase:
    start: int
    end: int
    text: str
    kind: str  # "status" | "timeline" | "diagnosis"


def _in_parens(text: str, start: int, end: int) -> tuple[int, int] | None:
    line_start, line_end = _line_bounds(text, start)
    open_at = text.rfind("(", line_start, start + 1)
    if open_at < 0 or ")" in text[open_at:start]:
        return None
    close_at = text.find(")", end - 1, line_end)
    if close_at < 0:
        return None
    return open_at, close_at


def _is_heading_line(line: str, names_on_line: int) -> bool:
    """A short heading ("RETURNING MID-2027", "### Injuries", "Out:") with no names.

    A bullet is never a heading: "- Completed five rehab outings" is a note.
    """
    if LIST_ITEM_RE.match(line) or names_on_line:
        return False
    raw = line.strip()
    body = raw.strip("#").strip().rstrip(":").strip()
    if not body or len(body.split()) > 6:
        return False
    return raw.startswith("#") or raw.endswith(":") or body.upper() == body


def injury_phrases(text: str) -> list[Phrase]:
    """Injury/return wording in cleaned text, each tagged with its kind."""
    found: list[Phrase] = []

    def overlaps(start: int, end: int) -> bool:
        return any(p.start < end and start < p.end for p in found)

    for regex, kind in ((TIMELINE_RE, "timeline"), (STATUS_RE, "status"), (DIAG_RE, "diagnosis")):
        for match in regex.finditer(text):
            if not overlaps(match.start(), match.end()):
                found.append(Phrase(match.start(), match.end(), match.group(0), kind))
    for match in WEAK_INJURY_RE.finditer(text):
        if overlaps(match.start(), match.end()):
            continue  # already inside a stronger phrase ("RETURNING MID-2027")
        line_start, line_end = _line_bounds(text, match.start())
        line = text[line_start:line_end]
        before = text[max(line_start, match.start() - 40):match.start()]
        word = match.group(0)
        if (
            word.startswith("(")
            or _in_parens(text, match.start(), match.end())
            or _is_heading_line(line, 0)
            or RETURN_CONTEXT_RE.search(before)
        ):
            kind = "diagnosis" if word.startswith("(") or word.upper().startswith("TJ") else "timeline"
            found.append(Phrase(match.start(), match.end(), word, kind))
    found.sort(key=lambda p: p.start)
    return found


@dataclass(frozen=True)
class InjuryClaim:
    label: str
    phrase: Phrase
    snippet: str
    context: str
    players: tuple[NameHit, ...]
    historical: bool
    negated: bool
    day_to_day: bool
    reports_activation: bool
    # Per bound name: the copy from the phrase's line through that name's line
    # (a heading and its row), and the name as written. A clearance must quote both.
    hit_contexts: tuple[str, ...] = ()
    hit_names: tuple[str, ...] = ()


_SEPARATORS_ONLY = re.compile(r"^[\s,&+·/]*(?:and\s+)?[\s,&+·/]*$", re.IGNORECASE)
_OTHER_FULL_NAME = re.compile(r"\b[A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+(?:Jr|Sr)\.?)?\b")


def _bind_injury(text: str, phrase: Phrase, names: list[NameHit]) -> list[NameHit]:
    start, end = phrase.start, phrase.end
    # 1. "Steele (TJ rehab)" / "Horton (mid-2027)": the name right before "(".
    parens = _in_parens(text, start, end)
    if parens:
        open_at = parens[0]
        before = [h for h in names if h.end <= open_at and not text[h.end:open_at].strip(" '’s")]
        if before:
            return [before[-1]]
    # 2. A heading line ("RETURNING MID-2027") owns the rows under it, up to
    #    the next heading or a blank line after at least one row.
    line_start, line_end = _line_bounds(text, start)
    on_line = [h for h in names if line_start <= h.start < line_end]
    if _is_heading_line(text[line_start:line_end], len(on_line)):
        bound: list[NameHit] = []
        cursor, rows, blanks = line_end + 1, 0, 0
        while cursor < len(text) and rows < 12:
            next_start, next_end = _line_bounds(text, cursor)
            row = text[next_start:next_end]
            cursor = next_end + 1
            if not row.strip():
                blanks += 1
                if rows or blanks > 1:
                    break
                continue
            row_names = [h for h in names if next_start <= h.start < next_end]
            if _is_heading_line(row, len(row_names)) or row.lstrip().startswith(("```", "#", "---")):
                break
            bound.extend(row_names)
            rows += 1
        return bound
    # 3. Same clause. The nearest name before the phrase, plus names joined to
    #    it by separators ("Steele, Horton and Brown are out until ...").
    s_start, s_end = _sentence_bounds(text, start)
    clause_start = max([s_start] + [text.rfind(mark, s_start, start) + len(mark)
                                     for mark in (";", " — ", " – ") if text.rfind(mark, s_start, start) >= 0])
    before = [h for h in names if clause_start <= h.start and h.end <= start]
    if not before:
        # "RETURNING MID-2027 (...): Steele, Horton" - the names that follow,
        # joined by separators, up to ";" or the end of the sentence.
        seg_end = min([i for i in (text.find(";", end, s_end),) if i >= 0] or [s_end])
        after = [h for h in names if end <= h.start and h.end <= seg_end]
        group: list[NameHit] = []
        for hit in after:
            if group and not _SEPARATORS_ONLY.match(text[group[-1].end:hit.start]):
                break
            group.append(hit)
        return group
    nearest = before[-1]
    between = text[nearest.end:start]
    # Someone else is the subject: "Assad faced Brandon Woodruff, who is returning".
    if _OTHER_FULL_NAME.search(between):
        return []
    if re.search(r"\b(?:who|which|whose)\b", between) and not re.match(r"^['’]?s?\s*,?\s*(?:who|whose)\b", between):
        return []
    group = [nearest]
    for hit in reversed(before[:-1]):
        if _SEPARATORS_ONLY.match(text[hit.end:group[0].start]):
            group.insert(0, hit)
        else:
            break
    return group


def injury_claims(label: str, text: str, players: list[Player]) -> list[InjuryClaim]:
    text = _clean(text)
    names = find_names(text, players)
    claims: list[InjuryClaim] = []
    for phrase in injury_phrases(text):
        bound = _bind_injury(text, phrase, names)
        if not bound:
            continue
        line_start, line_end = _line_bounds(text, phrase.start)
        s_start, s_end = _sentence_bounds(text, phrase.start)
        sentence = text[s_start:s_end]
        clause_before = text[max(s_start, phrase.start - 60):phrase.start]
        negated = bool(NEGATION_RE.search(text[max(s_start, phrase.start - 25):phrase.start])) or \
            phrase.text.lower().startswith("off")
        hit_contexts = []
        for hit in bound:
            span_start = _line_bounds(text, min(phrase.start, hit.start))[0]
            span_end = _line_bounds(text, max(phrase.start, hit.start))[1]
            hit_contexts.append(text[span_start:span_end])
        claims.append(InjuryClaim(
            label=label,
            phrase=phrase,
            snippet=re.sub(r"\s+", " ", text[line_start:line_end]).strip()[:200],
            context=text[line_start:line_end],
            players=tuple(bound),
            historical=bool(HISTORY_CUE_RE.search(clause_before)),
            negated=negated,
            day_to_day=bool(DAY_TO_DAY_RE.search(sentence)),
            reports_activation=bool(ACTIVATION_RE.search(sentence)),
            hit_contexts=tuple(hit_contexts),
            hit_names=tuple(text[hit.start:hit.end] for hit in bound),
        ))
    return claims


# --- rotation lists --------------------------------------------------------

@dataclass(frozen=True)
class RotationList:
    label: str
    snippet: str
    entries: tuple[str, ...]


def _entries_from(region: str) -> list[str]:
    region = re.sub(r"\([^)]*\)", " ", region)
    entries: list[str] = []
    for part in ENTRY_SPLIT_RE.split(region):
        part = LIST_ITEM_RE.sub("", part).strip(" .:*-–—>#\t")
        part = re.sub(r"^[^\w]+", "", part)
        match = NAME_TOKEN_RE.match(part)
        if match:
            entries.append(match.group(0).strip())
    return entries


def _is_entry_row(row: str) -> bool:
    body = LIST_ITEM_RE.sub("", row).strip()
    body = re.sub(r"^[^\w]+", "", body)
    if not body or not body[0].isupper():
        return False
    label = re.match(r"^([^:]{1,30}):", body)
    if label:
        words = label.group(1).strip().split()
        if not words or words[0].lower() in METADATA_LABELS or len(words) > 3:
            return False
    return len(body) <= 120


def rotation_lists(label: str, text: str) -> list[RotationList]:
    """Rotation lists, found by structure alone (so the outage path sees the same
    lists as the live path):

    - inline: "...rotation...: A + B · C" or "...rotation... = A + B", up to "=", ";",
      or the end of the sentence;
    - block: a line mentioning the rotation that ends with ":" (or a markdown
      heading that is not a STORY header), then entry rows (▸ - • 1.) with
      short ALL-CAPS sub-headings allowed between them.
    """
    text = _clean(text)
    found: list[RotationList] = []
    seen_lines: set[int] = set()
    for match in ROTATION_RE.finditer(text):
        line_start, line_end = _line_bounds(text, match.start())
        if line_start in seen_lines:
            continue
        seen_lines.add(line_start)
        line = text[line_start:line_end]
        if STORY_HEADER_RE.match(line) or DEPARTED_RE.search(line):
            continue
        after = text[match.end():line_end]
        inline = re.match(r"^[^:=\n]{0,60}?[:=]\s*(?P<region>.+)$", after)
        lines = [line.strip()]
        entries: list[str] = []
        if inline and inline.group("region").strip():
            head = text[line_start:match.end()] + after[:inline.start("region")]
            if NEED_RE.search(head):
                continue
            region = re.split(r"\s=|;|[.!?](?:\s|$)", inline.group("region"), maxsplit=1)[0]
            entries = _entries_from(region)
        elif line.rstrip().endswith(":") or line.lstrip().startswith("#"):
            if NEED_RE.search(line):
                continue
            cursor, blanks = line_end + 1, 0
            while cursor < len(text) and len(lines) < 20:
                next_start, next_end = _line_bounds(text, cursor)
                row = text[next_start:next_end]
                cursor = next_end + 1
                stripped = row.strip()
                if not stripped:
                    blanks += 1
                    if blanks > 1:
                        break
                    continue
                blanks = 0
                if stripped.startswith(("```", "#", "---", "[")):
                    break
                if LIST_ITEM_RE.match(row) and _is_entry_row(row):
                    if DEPARTED_RE.search(row):
                        break
                    entries.extend(_entries_from(row))
                    lines.append(stripped)
                    continue
                if _is_heading_line(row, 0) and stripped.upper() == stripped:
                    lines.append(stripped)
                    continue
                break
        if entries:
            snippet = re.sub(r"\s+", " ", " / ".join(lines)).strip()[:220]
            found.append(RotationList(label, snippet, tuple(entries)))
    return found


def roster_claims_present(items: list[tuple[str, str]]) -> bool:
    """True when any copy states a count, injury/return status or rotation list.

    Uses the same structural detectors as the live check. When the feed is
    down, a present claim is unverifiable, so it HOLDs.
    """
    for label, text in items:
        cleaned = _clean(text)
        if count_claims(label, cleaned) or injury_phrases(cleaned) or rotation_lists(label, cleaned):
            return True
    return False


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Issue:
    text: str
    context: str  # the copy the issue quotes (a clearance's claim must be inside it)
    clearable: bool = True
    # What this one issue is about: the phrase and the player's name as written,
    # the count phrase, or the listed entries. A clearance's claim must contain
    # every anchor, so clearing one claim never clears another on the same line.
    anchors: tuple[str, ...] = ()


_BODY_PART_RE = re.compile(
    r"\b(ucl|elbow|shoulder|spine|spinal|cervical|back|hamstring|oblique|neck|forearm|knee|"
    r"hip|lat|groin|calf|finger|wrist|ankle|hand|rib|blister)\b",
    re.IGNORECASE,
)


def _diagnosis_backed(phrase: str, record: ILRecord) -> bool:
    """Diagnosis wording the transactions feed itself shows, for a player on the IL.

    Tommy John, surgery and revisions are never in the feed: they need an article.
    """
    text = phrase.lower()
    if re.search(r"tommy\s+john|\bt\.?j\.?s?\b|surgery|revision", text):
        return False
    if re.fullmatch(r"\(?\s*(?:rehabb?ing|rehab|recovering)\s*\)?", text):
        return text.strip("() ").startswith("recover") or record.rehab_assignment
    part = _BODY_PART_RE.search(text)
    placement = record.placement.description.lower() if record.placement else ""
    return bool(part and part.group(1).lower() in placement)


def _names(players: list[Player]) -> str:
    return ", ".join(f"{p.full_name} ({p.games_started} GS)" for p in players) or "none"


CLEAR_HINT = (
    "Fix the copy, or, if this run's cited article backs it, a human adds it to "
    f"{CLEARANCE_FILE}."
)


def check_items(
    items: list[tuple[str, str]],
    roster: Roster,
    api: RosterAPI | None,
) -> list[Issue]:
    """Compare copy to the 40-man. Returns blocking issues (HOLD)."""
    issues: list[Issue] = []
    seen: set[str] = set()

    def add(text: str, context: str, clearable: bool = True, anchors: tuple[str, ...] = ()) -> None:
        if text not in seen:
            seen.add(text)
            issues.append(Issue(text, context, clearable, tuple(a for a in anchors if a)))

    as_of = _parse_date(roster.as_of)
    ref_year = reference_year(as_of)
    season_on = roster.in_season
    available = roster.available_starters()
    established = roster.established_starters()
    backed = (
        f"MLB Stats API 40-man on {roster.as_of}: {len(available)} pitchers with "
        f"{ESTABLISHED_STARTS}+ starts in {roster.stats_season} and Active status "
        f"({_names(available)}). That is a roster fact, not a health claim"
    )
    players = roster.players
    il_cache: dict[int, ILRecord | RosterUnavailable] = {}

    def il_record(player: Player) -> ILRecord | RosterUnavailable:
        if api is None:
            return RosterUnavailable("no feed")
        if player.person_id not in il_cache:
            try:
                il_cache[player.person_id] = api.il_record(player.person_id, roster.as_of)
            except RosterUnavailable as exc:
                il_cache[player.person_id] = exc
        return il_cache[player.person_id]

    for label, raw in items:
        text = _clean(raw)

        # a. Counts.
        for claim in count_claims(label, text, ref_year):
            quote = f"{label}: \"{claim.snippet}\""
            count_anchor = (claim.phrase,)
            if claim.kind == "departed":
                add(f"{quote} counts starters who left or are gone. The 40-man feed cannot "
                    f"compute that. HOLD. {CLEAR_HINT}", claim.snippet, anchors=count_anchor)
            elif claim.kind == "range":
                add(f"{quote} gives a range of starters. A range cannot be checked against the "
                    f"feed. HOLD. {backed}. {CLEAR_HINT}", claim.snippet, anchors=count_anchor)
            elif season_on:
                add(f"{quote} states a starter count in season, when rotations move weekly and "
                    f"the feed cannot compute it. HOLD. {CLEAR_HINT}", claim.snippet, anchors=count_anchor)
            elif claim.kind == "projection":
                add(f"{quote} counts {claim.value} healthy/confirmed/projected starters. Off the IL "
                    f"is not healthy, so the feed cannot compute that count. HOLD. {backed}. "
                    f"{CLEAR_HINT}", claim.snippet, anchors=count_anchor)
            elif claim.value is not None and claim.value != len(available):
                direction = "over-count" if claim.value > len(available) else "under-count"
                add(f"{quote} claims {claim.value} starters ({direction}). {backed}. HOLD.",
                    claim.snippet, anchors=count_anchor)

        # b. Injury / return wording.
        for claim in injury_claims(label, text, players):
            quote = f"{label}: \"{claim.snippet}\""
            phrase = claim.phrase
            for index, hit in enumerate(claim.players):
                # Clearance scope for this one (phrase, player) pair.
                hit_context = claim.hit_contexts[index] if index < len(claim.hit_contexts) else claim.context
                hit_name = claim.hit_names[index] if index < len(claim.hit_names) else ""
                pair = (phrase.text, hit_name) if hit_name else ()

                def add_injury(message: str, clearable: bool = True) -> None:
                    add(message, hit_context, clearable, pair)

                if len(hit.players) > 1:
                    add_injury(f"{quote} puts \"{phrase.text}\" next to an ambiguous name ({hit.text_label} "
                               f"are all on the 40-man). Unverifiable. HOLD: use the full name.")
                    continue
                player = hit.players[0]
                status = f"{player.status_desc or player.status_code} ({player.status_code})"
                if player.on_il:
                    stated = IL_DAYS_RE.search(phrase.text)
                    if claim.negated and phrase.kind == "status":
                        add_injury(f"{quote} says {player.full_name} is not on the IL; the 40-man on "
                                   f"{roster.as_of} lists him {status}. HOLD.")
                        continue
                    if stated and f"D{stated.group(1)}" != player.status_code:
                        add_injury(f"{quote} says \"{phrase.text}\" for {player.full_name}; the 40-man on "
                                   f"{roster.as_of} lists him {status}. HOLD.")
                        continue
                    if phrase.kind == "status":
                        continue  # IL status is what the feed shows
                    record = il_record(player)
                    if isinstance(record, RosterUnavailable):
                        add_injury(f"{quote}: could not read {player.full_name}'s IL transactions ({record}). "
                                   f"Unverifiable. HOLD.", clearable=False)
                        continue
                    if phrase.kind == "diagnosis" and _diagnosis_backed(phrase.text, record):
                        continue  # "oblique strain" named in his IL placement; rehab assignment on file
                    placement = record.placement.description.rstrip(".") if record.placement else "none found"
                    add_injury(f"{quote} says \"{phrase.text}\" for {player.full_name}. The 40-man on "
                               f"{roster.as_of} confirms he is on the IL ({player.status_code}), but the feed "
                               f"does not show this return timeline or diagnosis (his IL placement: "
                               f"{placement}). HOLD. {CLEAR_HINT}")
                    continue
                # Not on the IL.
                if claim.negated or (claim.day_to_day and phrase.kind != "timeline"):
                    continue  # "not on the injured list" / a day-to-day knock agree with the feed
                record = il_record(player)
                if isinstance(record, RosterUnavailable):
                    add_injury(f"{quote}: could not read {player.full_name}'s IL transactions ({record}). "
                               f"Unverifiable. HOLD.", clearable=False)
                    continue
                tx = record.latest
                stated = IL_DAYS_RE.search(phrase.text)
                length_ok = not stated or (tx is not None and f"{stated.group(1)}-day" in tx.description)
                if phrase.kind == "status" and claim.reports_activation and tx and tx.is_activation and length_ok:
                    continue  # "ACTIVATED from the 60-day IL" matches the feed
                backed_history = phrase.kind == "status" or (
                    phrase.kind == "diagnosis" and _diagnosis_backed(phrase.text, record))
                if claim.historical and tx is not None and backed_history and length_ok:
                    continue  # "was on the 60-day IL", "missed August with a neck strain": in the feed
                first_year = as_of.year - IL_LOOKBACK_SEASONS + 1
                latest = f"{tx.date}: {tx.description.rstrip('.')}" if tx else f"none since {first_year}"
                routine = ""
                if tx and tx.is_activation and "60-day" in tx.description and tx.date[5:7] in {"10", "11", "12"}:
                    routine = (" An offseason activation from the 60-day IL is routine and does not "
                               "prove health, so a return timeline still needs this run's article.")
                add_injury(f"{quote} says \"{phrase.text}\" for {player.full_name}, but the 40-man on "
                           f"{roster.as_of} lists him {status}, not on the injured list. Latest IL "
                           f"transaction: {latest}. HOLD.{routine} {CLEAR_HINT}")

        # c. Rotation lists.
        required = [p for p in established if p.active]
        for rotation in rotation_lists(label, text):
            quote = f"{label}: rotation list \"{rotation.snippet}\""
            listed: set[int] = set()
            for entry in rotation.entries:
                hits = find_names(entry, players)
                if not hits:
                    add(f"{quote} names \"{entry}\", who is not on the Cubs 40-man on {roster.as_of}. "
                        f"HOLD. {CLEAR_HINT}", rotation.snippet, anchors=(entry,))
                    continue
                for hit in hits:
                    if len(hit.players) > 1:
                        add(f"{quote} names \"{entry}\", which matches {hit.text_label}. "
                            f"Ambiguous. HOLD: use the full name.", rotation.snippet, anchors=(entry,))
                        continue
                    player = hit.players[0]
                    listed.add(player.person_id)
                    if not player.is_pitcher:
                        add(f"{quote} lists {player.full_name}, who is not a pitcher on the 40-man "
                            f"({player.position}). HOLD.", rotation.snippet, anchors=(entry,))
            if season_on:
                continue  # in season the omission set cannot be computed from the feed
            missing = [p for p in required if p.person_id not in listed]
            if missing:
                # An omission is about the whole list: the clearance must quote every entry.
                add(f"{quote} leaves out {_names(missing)}: 40-man pitchers with Active status and "
                    f"{ESTABLISHED_STARTS}+ starts in {roster.stats_season} (MLB Stats API, "
                    f"{roster.as_of}). HOLD: add them, or {CLEAR_HINT[0].lower() + CLEAR_HINT[1:]}",
                    rotation.snippet, anchors=rotation.entries)
    return issues


# ---------------------------------------------------------------------------
# Clearances (human sign-off against this run's cited article)
# ---------------------------------------------------------------------------

def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", _clean(text)).strip()


def load_clearances(content_folder: str) -> tuple[list[dict], list[str]]:
    """Valid clearance entries, plus notes about rejected ones."""
    path = os.path.join(content_folder, CLEARANCE_FILE)
    if not os.path.isfile(path):
        return [], []
    notes: list[str] = []
    try:
        with open(path, encoding="utf-8") as handle:
            payload = json.load(handle)
    except (OSError, ValueError) as exc:
        return [], [f"{CLEARANCE_FILE} could not be read ({exc}); no clearances applied."]
    research = ""
    for name in RESEARCH_FILES:
        try:
            with open(os.path.join(content_folder, name), encoding="utf-8") as handle:
                research += handle.read()
        except (OSError, UnicodeDecodeError):
            continue
    entries = payload.get("clearances") if isinstance(payload, dict) else None
    valid: list[dict] = []
    for index, entry in enumerate(entries if isinstance(entries, list) else []):
        if not isinstance(entry, dict):
            notes.append(f"{CLEARANCE_FILE} entry {index} is not an object; ignored.")
            continue
        claim = _norm(str(entry.get("claim") or ""))
        source = str(entry.get("source") or "").strip()
        approver = str(entry.get("approved_by") or "").strip()
        if len(claim) < 8 or not re.match(r"^https?://\S+$", source) or not approver:
            notes.append(f"{CLEARANCE_FILE} entry {index} needs claim (8+ chars), an http(s) source "
                         f"and approved_by; ignored.")
            continue
        if source not in research:
            notes.append(f"{CLEARANCE_FILE} entry {index}: {source} is not cited in this run's "
                         f"{' or '.join(RESEARCH_FILES)}; ignored.")
            continue
        valid.append({"claim": claim, "source": source, "approved_by": approver})
    return valid, notes


def _clears(clearance: dict, issue: Issue) -> bool:
    """A clearance clears an issue only when its claim is copy from that issue's
    context AND quotes every anchor of that issue (the phrase and the player's
    name, the count phrase, or every listed entry). Clearing "Horton (mid-2027)"
    therefore never clears "Steele (TJ rehab)" on the same line. An issue with no
    anchors cannot be cleared (fail closed)."""
    if not issue.clearable or not issue.anchors:
        return False
    claim = clearance["claim"]
    return claim in _norm(issue.context) and all(_norm(anchor) in claim for anchor in issue.anchors)


def apply_clearances(issues: list[Issue], clearances: list[dict]) -> tuple[list[Issue], list[str]]:
    open_issues: list[Issue] = []
    cleared: list[str] = []
    for issue in issues:
        match = next((c for c in clearances if _clears(c, issue)), None)
        if match:
            cleared.append(f"{issue.text} — cleared by {match['approved_by']} against {match['source']}")
        else:
            open_issues.append(issue)
    return open_issues, cleared


# ---------------------------------------------------------------------------
# Folder loading (same publishable set as mlb_schedule.py)
# ---------------------------------------------------------------------------

def _content_data_is_stale(content_folder: str) -> bool:
    """07-content-data.json is compiled from the markdown in Step 10b, after this
    check. A copy older than the markdown is from an earlier compile and would
    hold already-corrected text, so it is skipped (Step 10b rebuilds it)."""
    data_path = os.path.join(content_folder, CONTENT_DATA)
    newest = 0.0
    for name in PUBLISHABLE_FILES:
        path = os.path.join(content_folder, name)
        if os.path.isfile(path):
            newest = max(newest, os.path.getmtime(path))
    return newest > 0 and os.path.getmtime(data_path) + 2 < newest


def load_publishable_items(content_folder: str) -> tuple[list[tuple[str, str]], list[str]]:
    items: list[tuple[str, str]] = []
    notes: list[str] = []
    for name in PUBLISHABLE_FILES:
        path = os.path.join(content_folder, name)
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        if text.strip():
            items.append((name, text))
    articles = os.path.join(content_folder, "articles")
    if os.path.isdir(articles):
        for name in sorted(os.listdir(articles)):
            if not name.endswith(".html"):
                continue
            with open(os.path.join(articles, name), encoding="utf-8") as handle:
                text = handle.read()
            if text.strip():
                items.append((f"articles/{name}", text))
    data_path = os.path.join(content_folder, CONTENT_DATA)
    if os.path.isfile(data_path):
        if _content_data_is_stale(content_folder):
            notes.append(f"{CONTENT_DATA} is older than the markdown (an earlier compile); skipped. "
                         f"Step 10b recompiles it from the checked markdown.")
        else:
            with open(data_path, encoding="utf-8") as handle:
                payload = json.load(handle)
            items.extend(_items_from_content_data(payload))
    return items, notes


def _items_from_content_data(payload: dict) -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    if not isinstance(payload, dict):
        return items
    for story in payload.get("stories") or []:
        if not isinstance(story, dict):
            continue
        number = story.get("story_num", "?")
        for key in ("title", "angle"):
            value = story.get(key)
            if isinstance(value, str) and value.strip():
                items.append((f"{CONTENT_DATA} story {number} {key}", value))
        for post in story.get("x_posts") or []:
            if isinstance(post, dict) and isinstance(post.get("text"), str):
                items.append((f"{CONTENT_DATA} story {number} post", post["text"]))
    return items


# ---------------------------------------------------------------------------
# Report + entry points
# ---------------------------------------------------------------------------

def render_report(
    date_str: str,
    roster: Roster | None,
    issues: list[str],
    fetch_error: str | None,
    claims_present: bool,
    notes: list[str] | None = None,
    cleared: list[str] | None = None,
) -> dict:
    lines = [
        f"## Official MLB Roster ({date_str})",
        "",
        "Roster, rotation, starter-count, injury and return claims must trace to the MLB "
        "Stats API (40-man + transactions, via `Cubs/mlb_roster.py`) or an article cited "
        "in this run. story-history.md, earlier briefs, prior research and memory are "
        "never a source.",
        "",
    ]
    if roster is not None:
        available = roster.available_starters()
        lines.append(
            f"- 40-man pitchers with {ESTABLISHED_STARTS}+ starts in {roster.stats_season} and "
            f"Active status: {len(available)} — {_names(available)} (a roster fact, not a health claim)"
        )
        il = [p for p in roster.pitchers() if p.on_il]
        lines.append(f"- Pitchers on the IL: {', '.join(p.label() for p in il) or 'none'}")
        if roster.in_season:
            lines.append("- In season: starter counts and rotation omissions are not computable "
                         "from the feed; count claims HOLD unless cleared.")
    elif fetch_error:
        lines.append(f"- Roster feed: {fetch_error}")
    for note in notes or []:
        lines.append(f"- Note: {note}")
    lines.append("")
    if issues:
        lines.append("**Result: HOLD.** Fix or source these before this fact-check can pass.")
        lines.append("")
        lines.extend(f"- {issue}" for issue in issues)
    else:
        lines.append("**Result: no roster, rotation, count or injury mismatches.**")
        if fetch_error and not claims_present:
            lines.append("")
            lines.append("The roster feed was unreachable, and this copy states no roster claim.")
    if cleared:
        lines.append("")
        lines.append("Cleared by a human against this run's cited source:")
        lines.extend(f"- {item}" for item in cleared)
    return {"markdown": "\n".join(lines), "blocking": bool(issues), "issues": list(issues)}


def check_content_folder(content_folder: str, date_str: str, fetch=None) -> dict:
    """Fact-check hook. ``fetch(url) -> dict`` defaults to the live Stats API."""
    try:
        items, notes = load_publishable_items(content_folder)
    except (OSError, ValueError) as exc:  # includes UnicodeDecodeError, JSONDecodeError
        message = f"Could not read the brief folder {content_folder}: {exc}. HOLD."
        return render_report(date_str, None, [message], None, True)
    present = roster_claims_present(items)
    api = RosterAPI(fetch)
    try:
        roster = api.roster(date_str)
    except (RosterUnavailable, ValueError) as exc:
        fetch_error = f"could not read the MLB Stats API 40-man for {date_str}: {exc}"
        issues = []
        if present:
            issues = [
                f"Roster feed unavailable ({exc}). Roster, rotation, count and injury claims are "
                "unverifiable -> HOLD. Do not fall back to story-history.md, an earlier brief or memory."
            ]
        return render_report(date_str, None, issues, fetch_error, present, notes)
    found = check_items(items, roster, api)
    clearances, clearance_notes = load_clearances(content_folder)
    open_issues, cleared = apply_clearances(found, clearances)
    return render_report(
        date_str, roster, [i.text for i in open_issues], None, present,
        notes + clearance_notes, cleared,
    )


def format_roster(roster: Roster, api: RosterAPI) -> str:
    lines = [
        f"Official Cubs 40-man pitchers on {roster.as_of}",
        f"Source: {roster_url(roster.as_of, roster.stats_season)}",
        "",
    ]
    for player in sorted(roster.pitchers(), key=lambda p: (-(p.games_started or 0), p.full_name)):
        try:
            tx = api.latest_il_transaction(player.person_id, roster.as_of)
            latest = f"{tx.date}: {tx.description}" if tx else "no IL transaction found"
        except RosterUnavailable as exc:
            latest = f"IL lookup failed: {exc}"
        lines.append(f"- {player.label()} — latest IL: {latest}")
    available = roster.available_starters()
    lines.extend([
        "",
        f"40-man pitchers with {ESTABLISHED_STARTS}+ starts in {roster.stats_season} and Active "
        f"status: {len(available)} ({_names(available)}). Not a health claim.",
        "Copy counts, rotation lists and injury/return wording from this output or from an "
        "article cited in this run. Never from story-history.md.",
    ])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--date", required=True, help="Roster date, YYYY-MM-DD")
    parser.add_argument("--check", metavar="CONTENT_FOLDER", help="Check that brief folder")
    args = parser.parse_args(argv)
    try:
        if args.check:
            report = check_content_folder(args.check, args.date)
            print(report["markdown"])
            return 2 if report["blocking"] else 0
        api = RosterAPI()
        print(format_roster(api.roster(args.date), api))
    except (RosterUnavailable, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        print("Do not fill roster facts from story-history.md or memory.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
