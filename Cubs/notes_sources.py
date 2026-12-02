"""Cubs fact-check: HOLD a claim whose only cited source is a pipeline notes file.

story-history.md, story-history-archive.md, pipeline-status.md and earlier days'
research are never evidence (d468). On Nov 27, 2026 the research and fact-check
cited "Pipeline-status.md Nov 24 entry" and "established from prior pipeline
runs (story-history.md)" as the source for signings and rotation claims.

Line-level check over this run's research files. A line is a HOLD when it names
a notes file in a source position (a source word or a [bracket] citation) and
names no real source (a URL, a web domain, or the MLB Stats API scripts).
Lines that say a notes file is NOT a source pass.

verify-facts.py loads check_content_folder() like mlb_roster.py.
"""
import os
import re

FILES = ("00-research.md", "01-research-notes.md", "02-story-analysis.md")
NOTES_REF = re.compile(
    r"story[- ]history|pipeline[- ]status|pipeline (?:history|context|entr\w+)|\bfrom (?:the )?pipeline\b"
    r"|(?:prior|previous|earlier)(?: day'?s?)? (?:pipeline|research|briefs?|runs?|notes)"
    r"|(?:\b[A-Z][a-z]{2} \d{1,2}|\d{4}-\d\d-\d\d)\W{0,3}0[0-2]-[\w-]+\.md", re.I)
SOURCE_WORD = re.compile(
    r"\bsources?\b|\bcited\b|\bconfidence\b|\bconfirm\w*|\bestablished\b|\bverif\w*"
    r"|\bper\b|\baccording to\b|\bbased on\b|\breported\b|\bnoted\b|\bfrom\b|\[[^\]]*\]", re.I)
STRONG_SOURCE_WORD = re.compile(
    r"\bsources?\b|\bcited\b|\bconfidence\b|\bconfirm\w*|\bestablished\b|\bverif\w*", re.I)
# A URL or link target that itself points at a notes file is not a real source.
_NOTES_URL = re.compile(
    r"\]\([^)]*(?:story-history|pipeline-status|0[0-2]-[\w-]+\.md)[^)]*\)"
    r"|https?://\S*(?:story-history|pipeline-status|0[0-2]-[\w-]+\.md)\S*", re.I)
REAL_SOURCE = re.compile(
    r"https?://|\b[\w-]+\.(?:com|org|net|gov|edu|io|co|tv|news)\b|MLB Stats API|statsapi"
    r"|\b(?:ESPN|The Athletic|AP|Associated Press|NBC Sports|CBS Sports|MLB Network|MLB Trade Rumors"
    r"|MLBTR|Bleacher Nation|Yahoo Sports|USA Today|Chicago Tribune|Sun-Times|Marquee|FanGraphs"
    r"|Baseball Reference|Spotrac|Wikipedia|Passan|Rosenthal|Morosi|Nightengale|Sharma|Mooney)\b")
# Only a statement that a notes file is not a source suppresses the HOLD.
NEGATION = re.compile(
    r"\b(?:are|is) never (?:a |an )?(?:fact )?(?:source|evidence)\b|\bnever from\b"
    r"|\bnot (?:a |an )?(?:fact )?(?:source|evidence)\b|\bdo not (?:fall back|fill|use|cite|copy)\b", re.I)
# Coverage / style / process notes (what we posted, how we write) are not citations.
COVERAGE = re.compile(
    r"\bcovered\b|\bcoverage\b|\bstory arc\b|\bangle\b|\bconvention\b|\binstructions?\b"
    r"|\bcheck story-history\b|\bWINNER\b|\bLOSER\b|\ballcaps\w*|\bhashtag\w*|\bopening=|\bFOLLOW UP\b"
    r"|\bNEW STORY\b", re.I)


def notes_only_lines(text):
    """Return [(line_no, line)] whose only cited source is a notes file."""
    hits = []
    for no, line in enumerate(text.splitlines(), 1):
        if not NOTES_REF.search(line) or not SOURCE_WORD.search(line) or NEGATION.search(line):
            continue
        if COVERAGE.search(line) and not STRONG_SOURCE_WORD.search(line):
            continue
        if REAL_SOURCE.search(_NOTES_URL.sub(" ", line)):
            continue
        hits.append((no, line.strip()))
    return hits


def check_content_folder(content_folder, date_str):
    issues = []
    for name in FILES:
        path = os.path.join(content_folder, name)
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as fh:
                for no, line in notes_only_lines(fh.read()):
                    issues.append(f"{name}:{no}: only source is a pipeline notes file -> HOLD: {line[:200]}")
    title = f"## Notes Files Are Not Sources ({date_str})"
    if not issues:
        return {"markdown": f"{title}\n\nNo claim cites only story-history, pipeline-status or earlier research.",
                "blocking": False, "issues": []}
    body = "\n".join(f"- {i}" for i in issues)
    return {"markdown": (f"{title}\n\n**Result: HOLD.** Cite this run's source (league feed or a dated "
                         f"article) or cut the claim. Deleting the citation alone is not a fix.\n\n{body}"),
            "blocking": True, "issues": issues}
