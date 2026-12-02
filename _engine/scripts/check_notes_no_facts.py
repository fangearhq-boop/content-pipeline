#!/usr/bin/env python3
"""Fail when a pipeline notes file carries a fact-shaped line (d468, GS-91).

Cubs/story-history.md and Cubs/pipeline-status.md hold narrative and style
only: what we covered and when, the angle, tier, format and posting slot.
They are never evidence. Roster, injury, IL, contract, transaction, rotation,
count, record and status facts come from verified sources each run.

On Nov 27, 28 and 30, 2026 Cubs posts repeated stale lines from these files
("ZERO confirmed starters", "Steele rehabbing TJ", "King still unsigned").

Usage:
    python _engine/scripts/check_notes_no_facts.py            # the Cubs files
    python _engine/scripts/check_notes_no_facts.py FILE ...   # other files
Exit 0 = clean, 1 = fact-shaped line or missing header, 2 = file missing.
"""
import os
import re
import sys

DEFAULT_FILES = ("Cubs/story-history.md", "Cubs/pipeline-status.md")

# The header every notes file must carry. These exact lines are exempt.
HEADER = (
    "> NARRATIVE AND STYLE ONLY. These notes record what we covered and when, "
    "the angle, tier, format and posting slot. They are never evidence for a fact.",
    "> No roster, injury, IL, contract, transaction, rotation, count, record or "
    "status fact goes here. Facts come from verified sources each run (MLB Stats "
    "API via Cubs/mlb_roster.py and Cubs/mlb_schedule.py, or an article cited in "
    "that run).",
    "> `python _engine/scripts/check_notes_no_facts.py` fails when a fact-shaped "
    "line is added.",
)

_NUM = (r"(?:\d+|zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|"
        r"twelve|no|only|lone)")
_ROSTER_NOUN = (r"(?:starters?|arms?|spots?|slots?|pitchers?|relievers?|catchers?|"
                r"outfielders?|infielders?|openings?|options?)")
_NUMWORD = r"(?:one|two|three|four|five|six|seven|eight|nine|ten)"
_TEAM = (r"(?:Diamondbacks|D-backs|Braves|Orioles|Red Sox|Cubs|White Sox|Reds|Guardians"
         r"|Rockies|Tigers|Astros|Royals|Angels|Dodgers|Marlins|Brewers|Twins|Mets"
         r"|Yankees|Athletics|A's|Phillies|Pirates|Padres|Giants|Mariners|Cardinals"
         r"|Rays|Rangers|Blue Jays|Nationals)\b")

FACT_PATTERNS = (
    ("roster/rotation", re.compile(
        rf"\b{_NUM}\b(?:\s+[\w'-]+){{0,3}}\s+{_ROSTER_NOUN}\b"
        r"|\b\d{1,2}\s*(?:/|of)\s*40\b|\b\d{2}-man roster\b|\bopening day (?:roster|starter)\b"
        r"|\brotation (?:is |has )?(?:empty|broken|blank|set|full|crisis|emergency)\b"
        r"|\bblank slate\b|\b\d+(?:st|nd|rd|th)\s+(?:starter|spot|arm|SP|reliever)\b|\bSP\d\b"
        r"|\bpenciled in\b|\bback in \d{4}\b|\blockout (?:eve|looms|begins|starts|is)\b", re.I)),
    ("injury/IL", re.compile(
        r"\bIL\b|\bTJ\b|\bMRI\b|(?i:\binjured list\b|\binjur(?:y|ies|ed)\b|\bsurger(?:y|ies)\b"
        r"|\btommy john\b|\brehab\w*|\bout (?:for|until|through|indefinitely)\b|\bout \w+ weeks\b"
        r"|\bday-to-day\b|\bstrain\w*|\bsprain\w*|\bfracture\w*|\btorn\b"
        r"|\bsidelined\b|\bsetback\b|\bcleared to (?:throw|pitch|play)\b"
        r"|\bactivat\w+|\breinstat\w+|\bplaced on\b|\bhealthy\b|\bdiagnos\w+"
        r"|\breturn(?:s|ed|ing)?\b|\bknee\b|\bshoulder\b|\belbow\b|\boblique\b|\bhamstring\b"
        r"|\bwrist\b|\bankle\b|\bforearm\b|\bblister\b|\bappendectomy\b|\bcervical\b|\bspine\b)")),
    ("transaction", re.compile(
        r"\b(?:re-?sign(?:s|ed|ing)?|sign(?:s|ed|ing)?|agree(?:s|d)?|agreement"
        r"|trade[sd]?|release[sd]?|DFA(?:'?d)?|designated for assignment|claimed|claims? off"
        r"|waive[sdr]?|waivers|outright(?:s|ed)?|non-tender(?:ed)?|acquir(?:e|es|ed)"
        r"|extension|extend(?:s|ed)|deal|deals|contract|QO|qualifying offer"
        r"|opt(?:s|ed)?[- ]outs?|retire[sd]?|hire[sd]?|hiring|named|names|promot\w+|recall\w*"
        r"|option(?:s|ed)|call(?:ed)?[- ]?ups?|protect(?:s|ed)?|expos(?:e|es|ed)"
        r"|declin(?:e|es|ed)|lock(?:s|ed)? up|earn(?:s|ed)?|trimmed|cuts?|benched"
        r"|demot\w+|advance[sd]?|circling|chasing|interest|target(?:s|ed)?"
        r"|expected to)\b", re.I)),
    ("money", re.compile(
        r"\$\s?\d|\b\d+(?:\.\d+)?\s?(?:M|B|million|billion)\b", re.I)),
    ("N-year deal", re.compile(
        rf"\b\d+\s*-?\s*(?:yr|year)s?\b|\b{_NUMWORD}-year\b", re.I)),
    ("availability status", re.compile(
        r"\b(?:is|are|now|officially|still)\s+(?:a\s+|an\s+)?Cubs?\b|\bstill (?:a )?free agents?\b"
        r"|\bfree agents?\b|\bFA\b|\bunsigned\b|\bon (?:the )?market\b|\bremains? available\b"
        r"|\bheading to\b|\bopen to all\b"
        r"|\bstill out there\b|\bout on\b|\bCubs (?:are )?out\b|\bfront-?runners?\b"
        r"|\bfavou?rites?\b|\bofficial(?:ly)?\b|\bjoin(?:s|ed|ing)?\b|\bleav(?:e|es|ing)\b"
        r"|\bdepart\w*|\bgone\b|\bland(?:s|ed)?\b|\badd(?:s|ed)?\b|\bpursu\w+", re.I)),
    ("team move", re.compile(
        rf"\b(?:to|with|from)\s+(?:the\s+)?(?:[A-Z][a-z]+\s+)?{_TEAM}", re.I)),
    ("result/award", re.compile(
        r"\bwins?\b|\bwon\b|\bbeat(?:s|en)?\b|\bswe(?:pt|ep)\b|\bwalk-?off\b|\bchamp\w*"
        r"|\btitle\b|\blos(?:e|es|t|ing)\b|\bloss\b|\bdefeat\w*|\bMVP\b|\bCy Young\b"
        r"|\bGold Glove\b|\bAll-Star\b|\bSilver Slugger\b|\bRookie of the Year\b", re.I)),
    ("countdown", re.compile(
        r"\b\d+\s*-?\s*(?:days?|hours?)\s+(?:left|until|to|away|before|from)\b"
        r"|\b\d+-(?:day|hour)\b|\b(?:days?|hours?) left\b", re.I)),
    ("stat line", re.compile(
        r"(?<![\w.])\.\d{3}\b|\bERA\b|\bWAR\b|\bOPS\b"
        r"|\b\d+(?:\.\d+)?\+?\s*(?:HRs?|RBIs?|SBs?|Ks?|IP|BB|saves?|strikeouts?|innings"
        r"|homers?|home runs|wins|losses|starts|appearances|games|hits|runs|doubles|triples|walks)\b"
        r"|\b\d+-game\b|\bhitting streak\b"
        r"|(?<![\w-])\d{1,3}\s?[-–—]\s?\d{1,3}(?![\w-])"
        r"|\b[A-Z][\w.'-]*\s\d{1,2},\s+[A-Z][\w.'-]*(?:\s[A-Z][\w.'-]*)?\s\d{1,2}\b", re.I)),
    ("record/standing", re.compile(
        r"\b(?:records?|standings?|games? (?:back|behind|ahead|out)|first place|last place"
        r"|\d+(?:st|nd|rd|th) place|magic number|clinch\w*|eliminat\w*)\b", re.I)),
)

# Neutral topic labels (events, not claims). Removed before matching so a topic
# like "Trade deadline" or "Injury roundup" can be written; any claim next to
# them is still matched.
_NEUTRAL = re.compile(
    r"\btrade deadline\b|\bfree agency\b|\binjury (?:roundup|bulletin|update|report|coverage)\b"
    r"|\bsigning preview\b|\bgold gloves?\b|\ball-star (?:watch|game|break|voting)\b"
    r"|\bmvp (?:race|watch|vote|voting)\b|\bgame recap\b", re.I)

# pipeline-status.md: the insights/style-loop lines belong to run GS-92 and are
# left byte-identical here. They are not checked by this guard. Coverage rows
# ("- covered") are always checked, and an Insights section ends at the next
# heading of any level.
_STYLE_LOOP = re.compile(r"WINNER|LOSER|has_allcaps|(?i:insights?\b|hashtag|\bhook)")
_INSIGHTS_SECTION = re.compile(r"^##\s+Insights Summary\b")
_ANY_HEADING = re.compile(r"^#{1,6}\s")
_COVERAGE_ROW = re.compile(r"^\s*-\s+covered\b", re.I)
HEADER_MAX_START = 4  # the header block must start within the first lines


def fact_kinds(text):
    """Return the kinds of fact-shaped content found in text (empty = clean)."""
    text = _NEUTRAL.sub(" ", text)
    return [kind for kind, rx in FACT_PATTERNS if rx.search(text)]


def header_start(lines):
    """0-based index where the exact, ordered header block starts, or None."""
    n = len(HEADER)
    for i in range(min(HEADER_MAX_START, len(lines))):
        if tuple(lines[i:i + n]) == HEADER:
            return i
    return None


def scan_text(name, text):
    """Return (problems, header_ok). problems = [(line_no, kinds, line)]."""
    is_status = os.path.basename(name) == "pipeline-status.md"
    lines = text.splitlines()
    start = header_start(lines)
    header_ok = start is not None
    exempt = set(range(start, start + len(HEADER))) if header_ok else set()
    problems = []
    in_insights = False
    for idx, line in enumerate(lines):
        no = idx + 1
        if is_status and _ANY_HEADING.match(line):
            in_insights = bool(_INSIGHTS_SECTION.match(line))
        if idx in exempt:
            continue
        if (is_status and not _COVERAGE_ROW.match(line)
                and (in_insights or _STYLE_LOOP.search(line))):
            continue
        kinds = fact_kinds(line)
        if kinds:
            problems.append((no, kinds, line))
    return problems, header_ok


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    paths = argv or [os.path.join(root, p) for p in DEFAULT_FILES]
    status = 0
    for path in paths:
        if not os.path.isfile(path):
            print(f"MISSING: {path}")
            return 2
        with open(path, encoding="utf-8") as fh:
            problems, header_ok = scan_text(path, fh.read())
        if not header_ok:
            print(f"{path}: missing the NARRATIVE AND STYLE ONLY header")
            status = 1
        for no, kinds, line in problems:
            print(f"{path}:{no}: fact-shaped ({', '.join(kinds)}): {line[:160]}")
            status = 1
    if status == 0:
        print(f"OK: {len(paths)} notes file(s) carry narrative and style only")
    return status


if __name__ == "__main__":
    sys.exit(main())
