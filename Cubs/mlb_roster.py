#!/usr/bin/env python3
"""Official Cubs 40-man roster, IL status and rotation facts for the brief.

Roster, rotation, starter-count, injury and return claims come from the MLB
Stats API (public, no key), or from an article cited in this run's research.
They never come from story-history.md, an earlier brief, prior research, or
memory. On Nov 27 and Nov 28, 2026 posts said "TWO starters for Opening Day",
"That's SIX starters", "Steele (TJ rehab)" and "RETURNING MID-2027 / Steele ·
Horton · Ben Brown" because stale story-history lines overrode the sources.
The 40-man showed Steele, Horton and Brown activated from the 60-day IL on
2026-11-02, and Edward Cabrera (15 starts in 2026) was left out of every list.

Research:

    python Cubs/mlb_roster.py --date YYYY-MM-DD

Fact-check (also invoked by ``verify-facts.py`` for the Cubs niche):

    python Cubs/mlb_roster.py --date YYYY-MM-DD --check Cubs/cubs-content-YYYY-MM-DD

Exit 2 means a roster claim disagrees with the league feed, or cannot be
computed from it (HOLD). There is no "soften the wording" outcome.

Endpoints (GET only):
- 40-man: /api/v1/teams/112/roster?rosterType=40Man&date=D
  &hydrate=person(stats(type=season,season=S,group=pitching))
  fields used: roster[].person.{id,fullName,firstName,lastName,useName,
  useLastName}, roster[].position.{abbreviation,type}, roster[].status.{code,
  description}, roster[].person.stats[].splits[].stat.gamesStarted
- transactions: /api/v1/transactions?playerId=P&startDate=..&endDate=..
  fields used: transactions[].{date,effectiveDate,description,person.id}
"""

from __future__ import annotations

import argparse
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
# starter. The backed starter count is how many of them are on the 40-man and
# not on the injured list on the content date.
ESTABLISHED_STARTS = 5
# Latest IL transaction lookup walks back season by season, with no
# write-day window. Eight seasons covers any current 40-man IL history.
IL_LOOKBACK_SEASONS = 8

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

NUMBER_WORDS = {
    "zero": 0, "no": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
    "twelve": 12,
}
_NUM = r"\d{1,2}|" + "|".join(sorted(NUMBER_WORDS, key=len, reverse=True))
COUNT_RE = re.compile(
    rf"(?<![\w$#.\-/])(?P<num>{_NUM})\s+"
    r"(?P<filler>(?:[A-Za-z][\w'’\-]*\s+){0,2}?)"
    r"(?P<noun>starting\s+pitchers?|starters?|SPs?)\b",
    re.IGNORECASE,
)
# Words between the number and "starters" that make it something other than
# a count of the current staff ("one of the starters", "two more starters").
COUNT_FILLER_STOP = {
    "of", "the", "a", "an", "to", "for", "in", "and", "or", "with", "from",
    "his", "their", "our", "more", "additional", "new", "other", "former",
    "fa", "free-agent", "potential", "possible", "target", "targeted",
    # Signings are a transaction count, not a staff count ("no signed starters").
    "signed", "added", "acquired",
}
# "Assad is the only arm on the roster" is a count of one.
ONLY_RE = re.compile(
    r"\bonly\s+(?P<filler>(?:[A-Za-z][\w'’\-]*\s+){0,2}?)"
    r"(?:arm|starter|starting\s+pitcher|SP)\b(?!\s*(?:to|who)\b)",
    re.IGNORECASE,
)
# A line about what the club needs or targets is not a rotation list.
NEED_LINE_RE = re.compile(
    r"\b(?:need|needs|still\s+need|target|targets|shopping|wish\s*list|wants?)\b",
    re.IGNORECASE,
)
COUNT_NEED_RE = re.compile(
    r"\b(?:need|needs|needed|needing|add|adds|adding|sign|signs|signing|acquire|"
    r"acquiring|land|landing|target|targets|targeting|want|wants|another|"
    r"at\s+least|at\s+most|up\s+to|expected\s+to\s+add|look(?:ing)?\s+for)\s+$",
    re.IGNORECASE,
)
RANK_PREFIX_RE = re.compile(r"(?:No\.|#)\s*$", re.IGNORECASE)
DEPARTED_RE = re.compile(
    r"\b(?:elsewhere|gone|departed|departures?|lost|losses|leaving|walked|exodus|"
    r"(?:have|has|had|who)\s+left|left\s+(?:for|in|via|as)|"
    r"free\s+agen\w*|signed\s+with|playing\s+for|traded)\b|\(FA\)",
    re.IGNORECASE,
)

# Injury / return wording. "first half" and "second half" only count inside
# parentheses or on a short heading line (see _injury_matches).
INJURY_RE = re.compile(
    r"\b(?:"
    r"return(?:s|ing)?\s+(?:in\s+|by\s+)?(?:mid|early|late)[\s\-]?\d{4}"
    r"|back\s+(?:in|by)\s+(?:mid|early|late)[\s\-]?\d{4}"
    r"|(?:mid|early|late)[\s\-]\d{4}"
    r"|t\.?j\.?s?\s+(?:rehab|recovery|surgery)"
    r"|tommy\s+john(?:\s+(?:rehab|recovery|surgery))?"
    r"|(?:ucl|elbow|shoulder|spine|spinal|back|hamstring|oblique|neck|forearm)\s+"
    r"(?:surgery|rehab|recovery|injury|strain|revision)"
    r"|rehabb?ing|rehab|recovering"
    r"|out\s+(?:until|through|till|for)\s+(?:the\s+)?(?:season|year|\d{4}|mid|early|late|"
    r"jan\w*|feb\w*|mar\w*|apr\w*|may|jun\w*|jul\w*|aug\w*|sep\w*|oct\w*)"
    r"|sidelined|shelved|season[\s\-]ending"
    r"|(?:on|to)\s+the\s+(?:\d{1,2}-day\s+)?(?:il|injured\s+list)"
    r"|\d{1,2}-day\s+(?:il|injured\s+list)"
    r"|tjs?"
    r")\b",
    re.IGNORECASE,
)
# Copy that reports the activation itself ("ACTIVATED from 60-day IL") agrees
# with a feed whose latest IL transaction is that activation.
ACTIVATION_RE = re.compile(
    r"\b(?:activated|activation|reinstated|came\s+off|returned\s+from|back\s+from|"
    r"off\s+the\s+(?:il|injured\s+list))\b",
    re.IGNORECASE,
)
HALF_RE = re.compile(r"\b(?:first|second)\s+half\b", re.IGNORECASE)
IL_TX_RE = re.compile(r"injured list", re.IGNORECASE)
IL_OFF_RE = re.compile(r"\b(?:activated|reinstated)\b", re.IGNORECASE)
ROTATION_RE = re.compile(r"\brotation\b", re.IGNORECASE)
LIST_ITEM_RE = re.compile(r"^\s*(?:[▸•·*\-–>]|\d{1,2}[.)])\s*")
LIST_SEP_RE = re.compile(r"\s(?:\+|·|/|&|\|)\s|,|\s·|·\s|\+")


class RosterUnavailable(OSError):
    """The league feed could not be read. Claims become unverifiable (HOLD)."""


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


@dataclass
class Roster:
    as_of: str
    stats_season: int
    players: list[Player] = field(default_factory=list)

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
        """Established starters who are not on the injured list. This is the count."""
        return [p for p in self.established_starters() if not p.on_il]


def stats_season(on: date_cls) -> int:
    """Most recent season with a meaningful starts total on ``on``.

    Before June the current season has too few starts, so use last year.
    """
    return on.year if on.month >= 6 else on.year - 1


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
    except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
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
    for block in person.get("stats") or []:
        if isinstance(block, dict):
            splits.extend(s for s in block.get("splits") or [] if isinstance(s, dict))
    if not splits:
        return None
    totals = [s for s in splits if "team" not in s]
    chosen = totals or splits
    values = []
    for split in chosen:
        value = (split.get("stat") or {}).get("gamesStarted")
        if isinstance(value, int):
            values.append(value)
    if not values:
        return None
    return max(values) if totals else sum(values)


def roster_from_payload(payload: dict, as_of: str, season: int) -> Roster:
    if not isinstance(payload, dict) or not isinstance(payload.get("roster"), list):
        raise RosterUnavailable("40-man payload had no roster list")
    players: list[Player] = []
    for entry in payload["roster"]:
        if not isinstance(entry, dict):
            continue
        person = entry.get("person") or {}
        pid = person.get("id")
        full = person.get("fullName") or ""
        if not isinstance(pid, int) or not full:
            continue
        position = entry.get("position") or person.get("primaryPosition") or {}
        status = entry.get("status") or {}
        first = person.get("useName") or person.get("firstName") or full.split()[0]
        last = person.get("useLastName") or person.get("lastName") or full.split()[-1]
        players.append(Player(
            person_id=pid,
            full_name=full,
            first_name=first,
            last_name=last,
            position=position.get("abbreviation") or "",
            position_type=position.get("type") or "",
            status_code=status.get("code") or "",
            status_desc=status.get("description") or "",
            games_started=_games_started(person),
        ))
    if not players:
        raise RosterUnavailable("40-man payload was empty")
    return Roster(as_of=as_of, stats_season=season, players=players)


class RosterAPI:
    """Stats API reads with a per-run cache. ``fetch(url) -> dict`` is injectable."""

    def __init__(self, fetch=None):
        self._fetch = fetch or http_get_json
        self._cache: dict[str, dict] = {}

    def get(self, url: str) -> dict:
        if url not in self._cache:
            try:
                payload = self._fetch(url)
            except RosterUnavailable:
                raise
            except (OSError, ValueError) as exc:
                raise RosterUnavailable(str(exc)) from exc
            if not isinstance(payload, dict):
                raise RosterUnavailable(f"non-object JSON from {url}")
            self._cache[url] = payload
        return self._cache[url]

    def roster(self, date_str: str) -> Roster:
        season = stats_season(_parse_date(date_str))
        return roster_from_payload(self.get(roster_url(date_str, season)), date_str, season)

    def latest_il_transaction(self, person_id: int, date_str: str) -> ILTransaction | None:
        """Latest IL placement/transfer/activation on or before ``date_str``.

        Walks back one season at a time (no write-day window) and stops at the
        first season that has an IL transaction for this player.
        """
        end = _parse_date(date_str)
        for year in range(end.year, end.year - IL_LOOKBACK_SEASONS, -1):
            stop = date_str if year == end.year else f"{year}-12-31"
            payload = self.get(transactions_url(person_id, f"{year}-01-01", stop))
            found: list[ILTransaction] = []
            for tx in payload.get("transactions") or []:
                if not isinstance(tx, dict):
                    continue
                if ((tx.get("person") or {}).get("id")) != person_id:
                    continue
                text = tx.get("description") or ""
                if not IL_TX_RE.search(text):
                    continue
                when = tx.get("effectiveDate") or tx.get("date") or ""
                if when and when > date_str:
                    continue
                found.append(ILTransaction(date=str(when), description=text))
            if found:
                # Stable: later date wins; same-day ties keep feed order (last wins).
                return sorted(enumerate(found), key=lambda item: (item[1].date, item[0]))[-1][1]
        return None


# ---------------------------------------------------------------------------
# Copy parsing
# ---------------------------------------------------------------------------

def _clean(text: str) -> str:
    return text.replace("**", "").replace("__", "")


def _line_bounds(text: str, index: int) -> tuple[int, int]:
    start = text.rfind("\n", 0, index) + 1
    end = text.find("\n", index)
    return start, (len(text) if end < 0 else end)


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


def _is_abbrev_dot(text: str, cursor: int) -> bool:
    if text[cursor] != ".":
        return False
    before = text[max(0, cursor - 3):cursor]
    after = text[cursor + 1:cursor + 2]
    # "No. 4", "Jr.", "vs.", "2.90"
    return bool(re.search(r"(?:No|Jr|Sr|vs|St|Dr|Mr)$", before)) or after.isdigit()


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

    Surnames match as written (Title case) or in all caps. A surname shared
    by two 40-man players is returned as one ambiguous hit.
    """
    hits: list[NameHit] = []
    taken = [False] * len(text)

    def claim(start: int, end: int) -> bool:
        if any(taken[start:end]):
            return False
        for i in range(start, end):
            taken[i] = True
        return True

    full_forms: list[tuple[str, Player]] = []
    for player in players:
        forms = {player.full_name, f"{player.first_name} {player.last_name}"}
        for form in forms:
            full_forms.append((form, player))
    full_forms.sort(key=lambda item: len(item[0]), reverse=True)
    for form, player in full_forms:
        for variant in {form, form.upper()}:
            for match in re.finditer(rf"(?<![\w’']){re.escape(variant)}(?![\w’'])", text):
                if claim(match.start(), match.end()):
                    hits.append(NameHit(match.start(), match.end(), (player,)))

    by_last: dict[str, list[Player]] = {}
    for player in players:
        by_last.setdefault(player.last_name, []).append(player)
    for last, group in sorted(by_last.items(), key=lambda item: len(item[0]), reverse=True):
        for variant in {last, last.upper()}:
            for match in re.finditer(rf"(?<![\w’'.]){re.escape(variant)}(?![\w’'])", text):
                if claim(match.start(), match.end()):
                    hits.append(NameHit(match.start(), match.end(), tuple(group)))
    hits.sort(key=lambda hit: hit.start)
    return hits


@dataclass(frozen=True)
class CountClaim:
    label: str
    snippet: str
    value: int
    departed: bool
    phrase: str = ""


def count_claims(label: str, text: str) -> list[CountClaim]:
    text = _clean(text)
    claims: list[CountClaim] = []
    for match in COUNT_RE.finditer(text):
        raw = match.group("num").lower()
        value = int(raw) if raw.isdigit() else NUMBER_WORDS[raw]
        noun = match.group("noun").lower()
        plural = noun.endswith("s") and noun not in {"sp"}
        if value != 1 and not plural:
            continue
        if raw == "no" and not plural:
            continue
        filler = [w.lower() for w in match.group("filler").split()]
        if any(w in COUNT_FILLER_STOP for w in filler):
            continue
        prefix = text[max(0, match.start() - 40):match.start()]
        if RANK_PREFIX_RE.search(prefix) or COUNT_NEED_RE.search(prefix):
            continue
        s_start, s_end = _sentence_bounds(text, match.start())
        sentence = text[s_start:s_end]
        snippet = re.sub(r"\s+", " ", sentence).strip()[:160]
        claims.append(CountClaim(
            label, snippet, value, bool(DEPARTED_RE.search(sentence)), match.group(0),
        ))
    for match in ONLY_RE.finditer(text):
        filler = [w.lower() for w in match.group("filler").split()]
        if any(w in COUNT_FILLER_STOP for w in filler):
            continue
        s_start, s_end = _sentence_bounds(text, match.start())
        sentence = text[s_start:s_end]
        snippet = re.sub(r"\s+", " ", sentence).strip()[:160]
        claims.append(CountClaim(
            label, snippet, 1, bool(DEPARTED_RE.search(sentence)), match.group(0),
        ))
    return claims


def _in_parens(text: str, start: int, end: int) -> tuple[int, int] | None:
    line_start, line_end = _line_bounds(text, start)
    open_at = text.rfind("(", line_start, start)
    if open_at < 0 or ")" in text[open_at:start]:
        return None
    close_at = text.find(")", end, line_end)
    if close_at < 0:
        return None
    return open_at, close_at


def _is_heading_line(line: str, names_on_line: int) -> bool:
    """A short heading ("RETURNING MID-2027", "### Injuries", "Out:") with no names.

    A bullet is never a heading: "- Completed five rehab outings" is a note,
    not a label for the lines under it.
    """
    if LIST_ITEM_RE.match(line) or names_on_line:
        return False
    raw = line.strip()
    body = raw.strip("#").strip().rstrip(":").strip()
    if not body or len(body.split()) > 6:
        return False
    return raw.startswith("#") or raw.endswith(":") or body.upper() == body


@dataclass(frozen=True)
class InjuryClaim:
    label: str
    phrase: str
    snippet: str
    players: tuple[NameHit, ...]
    reports_activation: bool  # the line says he came off the IL


def injury_phrases(text: str) -> list[tuple[int, int, str]]:
    """(start, end, phrase) for injury/return wording in cleaned text."""
    found = [(m.start(), m.end(), m.group(0)) for m in INJURY_RE.finditer(text)]
    for match in HALF_RE.finditer(text):
        line_start, line_end = _line_bounds(text, match.start())
        line = text[line_start:line_end]
        if _in_parens(text, match.start(), match.end()) or _is_heading_line(line.replace(match.group(0), ""), 0):
            found.append((match.start(), match.end(), match.group(0)))
    found.sort()
    return found


def injury_claims(label: str, text: str, players: list[Player]) -> list[InjuryClaim]:
    text = _clean(text)
    names = find_names(text, players)
    claims: list[InjuryClaim] = []
    for start, end, phrase in injury_phrases(text):
        bound = _bind_injury(text, start, end, names)
        if not bound:
            continue
        line_start, line_end = _line_bounds(text, start)
        line = text[line_start:line_end]
        snippet = re.sub(r"\s+", " ", line).strip()[:160]
        claims.append(InjuryClaim(
            label, phrase, snippet, tuple(bound), bool(ACTIVATION_RE.search(line)),
        ))
    return claims


def _bind_injury(text: str, start: int, end: int, names: list[NameHit]) -> list[NameHit]:
    # 1. "Steele (TJ rehab)" / "Horton (mid-2027)": the name right before "(".
    parens = _in_parens(text, start, end)
    if parens:
        open_at = parens[0]
        before = [h for h in names if h.end <= open_at and not text[h.end:open_at].strip()]
        if before:
            return [before[-1]]
    # 2. Heading line ("RETURNING MID-2027") binds the names on the lines under it.
    line_start, line_end = _line_bounds(text, start)
    on_line = [h for h in names if line_start <= h.start < line_end]
    if _is_heading_line(text[line_start:line_end], len(on_line)):
        bound: list[NameHit] = []
        cursor = line_end + 1
        for _ in range(8):
            if cursor >= len(text):
                break
            next_start, next_end = _line_bounds(text, cursor)
            line = text[next_start:next_end]
            if not line.strip():
                break
            bound.extend(h for h in names if next_start <= h.start < next_end)
            cursor = next_end + 1
        return bound
    # 3. Same clause: names in the comma segment, else the nearest name before
    #    the phrase in the sentence, else names after it in the segment.
    s_start, s_end = _sentence_bounds(text, start)
    seg_start = max(s_start, text.rfind(",", s_start, start) + 1, text.rfind("—", s_start, start) + 1)
    seg_end_candidates = [i for i in (text.find(",", end, s_end), text.find("—", end, s_end)) if i >= 0]
    seg_end = min(seg_end_candidates) if seg_end_candidates else s_end
    in_segment = [h for h in names if seg_start <= h.start and h.end <= start]
    if in_segment:
        return in_segment
    earlier = [h for h in names if s_start <= h.start and h.end <= start]
    if earlier:
        return [earlier[-1]]
    return [h for h in names if end <= h.start and h.end <= seg_end]


@dataclass(frozen=True)
class RotationList:
    label: str
    snippet: str
    names: tuple[NameHit, ...]


def rotation_lists(label: str, text: str, players: list[Player]) -> list[RotationList]:
    """Rotation lists: a "rotation" line with 2+ roster names joined by + · , /,
    or a "rotation" line followed by list lines (▸ - • 1.) and short headings.
    """
    text = _clean(text)
    names = find_names(text, players)
    found: list[RotationList] = []
    used_lines: set[int] = set()
    for match in ROTATION_RE.finditer(text):
        line_start, line_end = _line_bounds(text, match.start())
        if line_start in used_lines:
            continue
        used_lines.add(line_start)
        line = text[line_start:line_end]
        if DEPARTED_RE.search(line) or NEED_LINE_RE.search(line):
            continue
        collected = [h for h in names if line_start <= h.start < line_end and h.start > match.start() - 200]
        lines = [line.strip()]
        cursor = line_end + 1
        blank_run = 0
        # Only an intro line ("...rotation stands:" or a "### Rotation" heading)
        # owns the list lines under it. A bullet that merely mentions the
        # rotation does not own its sibling bullets.
        intro = line.rstrip().endswith(":") or line.lstrip().startswith("#")
        for _ in range(16 if intro else 0):
            if cursor >= len(text):
                break
            next_start, next_end = _line_bounds(text, cursor)
            row = text[next_start:next_end]
            stripped = row.strip()
            cursor = next_end + 1
            if not stripped:
                blank_run += 1
                if blank_run > 1:
                    break
                continue
            if stripped.startswith(("```", "#", "---", "[")):
                break
            row_names = [h for h in names if next_start <= h.start < next_end]
            if LIST_ITEM_RE.match(row) or (row_names and LIST_SEP_RE.search(row) and len(stripped) <= 120):
                if DEPARTED_RE.search(row):
                    break
                collected.extend(row_names)
                lines.append(stripped)
                used_lines.add(next_start)
                blank_run = 0
                continue
            if _is_heading_line(row, len(row_names)) and stripped.upper() == stripped:
                lines.append(stripped)
                blank_run = 0
                continue
            break
        pitchers = [h for h in collected if any(p.is_pitcher for p in h.players)]
        distinct = {h.players for h in pitchers}
        if len(distinct) < 2:
            continue
        if len(lines) == 1 and not LIST_SEP_RE.search(line):
            continue
        snippet = re.sub(r"\s+", " ", " / ".join(lines)).strip()[:200]
        found.append(RotationList(label, snippet, tuple(pitchers)))
    return found


def roster_claims_present(items: list[tuple[str, str]]) -> bool:
    """True when any copy states a count, injury/return status or rotation list.

    Used when the feed is down: a present claim is unverifiable, so HOLD.
    """
    for label, text in items:
        cleaned = _clean(text)
        if count_claims(label, cleaned):
            return True
        if injury_phrases(cleaned):
            return True
        for match in ROTATION_RE.finditer(cleaned):
            line_start, line_end = _line_bounds(cleaned, match.start())
            if LIST_SEP_RE.search(cleaned[line_start:line_end]) or cleaned[line_end:line_end + 3].strip()[:1] in {"▸", "-", "•", "*"}:
                return True
    return False


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def _names(players: list[Player]) -> str:
    return ", ".join(f"{p.full_name} ({p.games_started} GS)" for p in players) or "none"


def check_items(
    items: list[tuple[str, str]],
    roster: Roster,
    api: RosterAPI | None,
) -> list[str]:
    """Compare copy to the 40-man. Returns blocking issue strings (HOLD)."""
    issues: list[str] = []
    seen: set[str] = set()

    def add(issue: str) -> None:
        if issue not in seen:
            seen.add(issue)
            issues.append(issue)

    available = roster.available_starters()
    established = roster.established_starters()
    backed = (
        f"MLB Stats API 40-man on {roster.as_of} backs {len(available)}: "
        f"{_names(available)} (40-man pitchers not on the IL with "
        f"{ESTABLISHED_STARTS}+ starts in {roster.stats_season})"
    )
    players = roster.players

    for label, text in items:
        # a. Counts.
        for claim in count_claims(label, text):
            if claim.departed:
                add(
                    f"{label}: \"{claim.snippet}\" states a count of {claim.value} starters "
                    f"who left or are gone. That count cannot be computed from the 40-man feed. "
                    f"HOLD: cite this run's article for it, or cut the number."
                )
                continue
            if claim.value != len(available):
                direction = "over-count" if claim.value > len(available) else "under-count"
                add(
                    f"{label}: \"{claim.snippet}\" claims {claim.value} starters ({direction}). "
                    f"{backed}. HOLD."
                )

        # b. Injury / return wording.
        for claim in injury_claims(label, text, players):
            for hit in claim.players:
                if len(hit.players) > 1:
                    add(
                        f"{label}: \"{claim.snippet}\" puts \"{claim.phrase}\" next to an "
                        f"ambiguous name ({hit.text_label} are both on the 40-man). "
                        f"Unverifiable. HOLD: use the full name."
                    )
                    continue
                player = hit.players[0]
                if player.on_il:
                    continue
                latest = "not checked"
                routine = ""
                if api is not None:
                    try:
                        tx = api.latest_il_transaction(player.person_id, roster.as_of)
                    except RosterUnavailable as exc:
                        add(
                            f"{label}: \"{claim.snippet}\": could not read {player.full_name}'s "
                            f"IL transactions ({exc}). Unverifiable. HOLD."
                        )
                        continue
                    if tx and tx.is_activation and claim.reports_activation:
                        # "Palencia ACTIVATED from 60-day IL" matches the feed.
                        continue
                    first_year = int(roster.as_of[:4]) - IL_LOOKBACK_SEASONS + 1
                    latest = (
                        f"{tx.date}: {tx.description.rstrip('.')}" if tx
                        else f"none since {first_year}"
                    )
                    if tx and tx.is_activation and "60-day" in tx.description and tx.date[5:7] in {"10", "11", "12"}:
                        routine = (
                            " An offseason activation from the 60-day IL is routine and does not "
                            "prove health, so a return timeline still needs this run's cited article."
                        )
                add(
                    f"{label}: \"{claim.snippet}\" says \"{claim.phrase}\" for "
                    f"{player.full_name}, but the 40-man on {roster.as_of} lists him as "
                    f"{player.status_desc or player.status_code} (not on the injured list). "
                    f"Latest IL transaction: {latest}. HOLD: an injury or return claim needs "
                    f"the league feed or an article cited in this run; a human clears it "
                    f"against that article, or the wording is cut.{routine}"
                )

        # c. Rotation lists that leave out established starters.
        required = [p for p in established if not p.on_il]
        for rotation in rotation_lists(label, text, players):
            listed = {p.person_id for hit in rotation.names for p in hit.players}
            missing = [p for p in required if p.person_id not in listed]
            if missing:
                add(
                    f"{label}: rotation list \"{rotation.snippet}\" leaves out "
                    f"{_names(missing)}: 40-man pitchers not on the IL with "
                    f"{ESTABLISHED_STARTS}+ starts in {roster.stats_season} "
                    f"(MLB Stats API, {roster.as_of}). HOLD: add them or say why not, with a source."
                )
    return issues


# ---------------------------------------------------------------------------
# Folder loading (same publishable set as mlb_schedule.py)
# ---------------------------------------------------------------------------

def load_publishable_items(content_folder: str) -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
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
    data_path = os.path.join(content_folder, "07-content-data.json")
    if os.path.isfile(data_path):
        with open(data_path, encoding="utf-8") as handle:
            payload = json.load(handle)
        items.extend(_items_from_content_data(payload))
    return items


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
                items.append((f"07-content-data.json story {number} {key}", value))
        for post in story.get("x_posts") or []:
            if isinstance(post, dict) and isinstance(post.get("text"), str):
                items.append((f"07-content-data.json story {number} post", post["text"]))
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
            f"- Backed starter count: {len(available)} — {_names(available)} "
            f"(40-man pitchers not on the IL, {ESTABLISHED_STARTS}+ starts in {roster.stats_season})"
        )
        il = [p for p in roster.pitchers() if p.on_il]
        lines.append(f"- Pitchers on the IL: {', '.join(p.label() for p in il) or 'none'}")
    elif fetch_error:
        lines.append(f"- {fetch_error}")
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
    return {"markdown": "\n".join(lines), "blocking": bool(issues), "issues": list(issues)}


def check_content_folder(content_folder: str, date_str: str, fetch=None) -> dict:
    """Fact-check hook. ``fetch(url) -> dict`` defaults to the live Stats API."""
    try:
        items = load_publishable_items(content_folder)
    except (OSError, json.JSONDecodeError) as exc:
        message = f"Could not read the brief folder {content_folder}: {exc}. HOLD."
        return render_report(date_str, None, [message], message, True)
    present = roster_claims_present(items)
    api = RosterAPI(fetch)
    try:
        roster = api.roster(date_str)
    except (RosterUnavailable, ValueError) as exc:
        fetch_error = (
            f"Could not read the MLB Stats API 40-man for {date_str}: {exc}. "
            "Roster, rotation, count and injury claims are unverifiable -> HOLD. "
            "Do not fall back to story-history.md, an earlier brief or memory."
        )
        issues = [fetch_error] if present else []
        return render_report(date_str, None, issues, fetch_error, present)
    issues = check_items(items, roster, api)
    return render_report(date_str, roster, issues, None, present)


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
        f"Backed starter count: {len(available)} ({_names(available)}).",
        "Copy counts, rotation lists and injury/return wording from this output or "
        "from an article cited in this run. Never from story-history.md.",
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
