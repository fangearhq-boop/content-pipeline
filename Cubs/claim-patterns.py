"""
FanGear HQ Cubs Niche — Claim Pattern Extraction

This module is dynamically loaded by the universal verify-facts.py script.
It extracts MLB/Cubs-specific factual claims beyond the universal date/time checks.

Exported function:
    extract_niche_claims(text, claim_list, story_num)

Claim dict format (must match universal engine expectations):
    {'type': str, 'value': str, 'context': str, 'story': str, 'priority': int}

Handles:
- Player ages (N years old, age N) — Priority 1 (HIGH)
  NEVER calculate ages from birth dates — verify from a reliable source.
- Scores (beat/won/lost N-N) — Priority 2
- Records (W-L patterns with context filtering) — Priority 2
- Player stats (.312 BA, 2.85 ERA, 14 HRs, WAR, wRC+, etc.) — Priority 3
- Contract values ($N million, N-year deal) — Priority 2
- Rankings (#N, No. N, ranked Nth) — Priority 3
- Historical claims (first time since, franchise record, career-high) — Priority 2

NOTE: Time/date/day-of-week claims are handled by the universal engine.
Only niche-specific patterns are extracted here.

First-pitch clocks and ballparks are not cleared by this extractor. The Cubs
fact-check runs Cubs/mlb_schedule.py (from verify-facts.py) and compares
publishable copy to the Stats API gameDate in America/Chicago and venue.name.
Two secondary sites agreeing is not a source for those, or for a game line
when the Stats API box score exists.

Roster counts ("That's SIX starters", "zero confirmed starters", "the only
arm") and injury/return wording ("RETURNING MID-2027", "Steele (TJ rehab)",
"out until July 2027") are surfaced here as Priority 1 claims, using the same
patterns as Cubs/mlb_roster.py. verify-facts.py also runs that module, which
compares them to the MLB Stats API 40-man and IL transactions and fails the
fact-check on a mismatch. Prior research and story-history.md are never a
source for them.
"""

import importlib.util
import os
import re
import sys

_ROSTER_MODULE = None


def _roster_patterns():
    """Load Cubs/mlb_roster.py once so both checks share one set of patterns."""
    global _ROSTER_MODULE
    if _ROSTER_MODULE is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mlb_roster.py")
        spec = importlib.util.spec_from_file_location("cubs_claims_mlb_roster", path)
        module = importlib.util.module_from_spec(spec)
        # dataclass needs the module registered before execution.
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        _ROSTER_MODULE = module
    return _ROSTER_MODULE


def is_date_range(text, start, end):
    """Check if a W-L pattern appears as part of a date range (e.g., 'Jan 5-7')."""
    before = text[max(0, start - 20):start]
    return bool(re.search(
        r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2}\s*[-–]?\s*$',
        before
    ))


def is_page_or_section_ref(text, start, end):
    """Check if a W-L pattern is part of a page/section reference (e.g., 'page 8-2')."""
    before = text[max(0, start - 15):start]
    return bool(re.search(r'(?:page|pages|section|steps?|items?)\s*$', before))


def extract_niche_claims(text, claim_list, story_num):
    """
    Extract Cubs/MLB-specific factual claims from text.

    Called by the universal verify-facts.py engine via dynamic import.
    Appends claim dicts to claim_list with keys: type, value, context, story, priority.

    Args:
        text: The story text to analyze
        claim_list: List to append claims to (modified in place)
        story_num: The story number being processed
    """

    def get_context(match, radius=50):
        ctx = text[max(0, match.start() - radius):match.end() + radius].strip()
        return re.sub(r'\s+', ' ', ctx)

    # 1. PLAYER AGES: "N years old", "N-year-old", "age N" — Priority 1 (HIGH)
    # These are HIGH because LLMs frequently get ages wrong (off-by-one from
    # birth date math, stale training data, etc.). Always verify from a source.
    for match in re.finditer(
        r'\b(\d{1,2})\s*[-–]?\s*year[-–\s]*old\b|\bage[d]?\s+(\d{1,2})\b|\b(\d{1,2})\s+years\s+old\b',
        text, re.IGNORECASE
    ):
        claim_list.append({
            'type': 'Age',
            'value': match.group().strip()[:80],
            'context': get_context(match, 40),
            'story': story_num,
            'priority': 1
        })

    # 2. SCORES: beat/won/lost N-N — Priority 2
    for match in re.finditer(
        r'(?:won|beat|defeated|lost\s+to|fell\s+to)\s+(?:[A-Z#][\w\s.\'#]*?)\s+(\d{1,2})-(\d{1,2})\b',
        text, re.IGNORECASE
    ):
        claim_list.append({
            'type': 'Score',
            'value': match.group().strip()[:80],
            'context': get_context(match, 30),
            'story': story_num,
            'priority': 2
        })

    # 3. RECORDS: W-L patterns with context filtering — Priority 2
    for match in re.finditer(r'\b(\d{1,2})-(\d{1,2})\b', text):
        w, l = int(match.group(1)), int(match.group(2))
        if w + l < 2 or w + l > 162:
            continue
        if is_date_range(text, match.start(), match.end()):
            continue
        if is_page_or_section_ref(text, match.start(), match.end()):
            continue
        before = text[max(0, match.start() - 60):match.start()]
        if not re.search(r'(?:record|start|went|going|improved|dropped|moved|sits|at|is)\s*$|'
                         r'(?:[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s*\(?\s*$', before, re.IGNORECASE):
            if not re.search(r'\(\s*$', before):
                continue
        claim_list.append({
            'type': 'Record',
            'value': match.group(),
            'context': get_context(match),
            'story': story_num,
            'priority': 2
        })

    # 4. RANKINGS: #N, No. N, ranked Nth — Priority 3
    for match in re.finditer(r'(?:#|No\.\s*)(\d{1,2})\b', text):
        claim_list.append({
            'type': 'Ranking',
            'value': match.group(),
            'context': get_context(match, 40),
            'story': story_num,
            'priority': 3
        })

    # 5. PLAYER STATS: .312 BA, 2.85 ERA, 14 HRs, WAR, wRC+, etc. — Priority 3
    for match in re.finditer(
        r'(?:\d+\.)?\d+\s*(?:BA|ERA|HRs?|RBIs?|SO|BB|AVG|OBP|SLG|OPS|Ks?|SB|IP|WAR|wRC\+|FIP|WHIP)\b',
        text, re.IGNORECASE
    ):
        claim_list.append({
            'type': 'Stat',
            'value': match.group().strip(),
            'context': get_context(match, 40),
            'story': story_num,
            'priority': 3
        })

    # 6. CONTRACT VALUES: $N million, N-year deal — Priority 2
    for match in re.finditer(
        r'\$\d+(?:\.\d+)?\s*(?:million|mil|M)\b|\b\d+[-–]\s*year\s+(?:deal|contract|extension)\b',
        text, re.IGNORECASE
    ):
        claim_list.append({
            'type': 'Contract',
            'value': match.group().strip()[:80],
            'context': get_context(match, 40),
            'story': story_num,
            'priority': 2
        })

    # 7. HISTORICAL CLAIMS: first time since, franchise record, career-high — Priority 2
    for match in re.finditer(
        r'(?:first\s+time\s+since|franchise\s+record|program\s+record|career[- ]high|all[- ]time|'
        r'best\s+start\s+since|longest\s+streak|club\s+record|'
        r'MLB\s+record|consecutive)',
        text, re.IGNORECASE
    ):
        claim_list.append({
            'type': 'Historical',
            'value': match.group().strip(),
            'context': get_context(match, 50),
            'story': story_num,
            'priority': 2
        })

    # 8. ROSTER / ROTATION COUNTS — Priority 1 (HIGH)
    # "TWO starters for Opening Day", "That's SIX starters", "zero confirmed
    # starters", "the only arm on the roster". Checked against the 40-man by
    # Cubs/mlb_roster.py; a count that cannot be computed there is a HOLD.
    roster = _roster_patterns()
    for claim in roster.count_claims(story_num, text):
        claim_list.append({
            'type': 'Roster count',
            'value': (claim.phrase or f"{claim.value} starters").strip()[:80],
            'context': claim.snippet[:120],
            'story': story_num,
            'priority': 1
        })

    # 9. INJURY / RETURN STATUS — Priority 1 (HIGH)
    # "RETURNING MID-2027", "Steele (TJ rehab)", "rehabbing", "out until July
    # 2027", "(mid-2027)". Checked against 40-man status and the player's
    # latest IL transaction, with no date window.
    cleaned = text.replace("**", "").replace("__", "")
    for start, end, phrase in roster.injury_phrases(cleaned):
        context = cleaned[max(0, start - 50):end + 50].strip()
        claim_list.append({
            'type': 'Injury/Return',
            'value': phrase.strip()[:80],
            'context': re.sub(r'\s+', ' ', context),
            'story': story_num,
            'priority': 1
        })
