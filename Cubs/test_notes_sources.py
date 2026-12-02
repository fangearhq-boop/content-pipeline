"""Notes files are never a source: Cubs fact-check HOLD (d468, GS-91, spec G8).

Run: python -m pytest Cubs/test_notes_sources.py

No network. The HOLD lines are copied by hand from the Nov 27, 2026 Cubs run
(00-research.md and 06-fact-check-log.md in the RCA), where pipeline-status.md
and story-history.md were cited as the source for signings and rotation claims.
Expected values are literals, not computed by the code under test.
"""
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

_spec = importlib.util.spec_from_file_location("notes_sources", os.path.join(HERE, "notes_sources.py"))
ns = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ns)

# Nov 27, 2026 run: each line's only cited source is one of our notes files.
NOTES_ONLY = [
    "**Confidence:** HIGH (confirmed in pipeline-status Nov 24)",
    "- **Source cited:** Pipeline-status.md Nov 25 entry — \"Taira Blue Jays CLOSED\"",
    "  - Imanaga: departed in FA ✅ established from prior pipeline runs (story-history.md)",
]
# Lines that must pass: a real source alongside, a line saying notes are NOT a
# source (mlb_roster.py output pasted into research), a plain coverage reference.
MUST_PASS = [
    "**Source:** bleedcubbieblue.com (various), pipeline-status.md (Nov 18, Nov 20)",
    "- Russell won Azerbaijan (his 3rd 2026 victory) [racingnews365.com, story-history.md]",
    "in this run. story-history.md, earlier briefs, prior research and memory are never a source.",
    "article cited in this run. Never from story-history.md.",
    "- **Angle:** FOLLOW UP (story-history Nov 29 covered the CBA countdown)",
    "- **Source cited:** MLB Trade Rumors (Nov 2026)",
]


def test_hold_on_notes_only_source():
    folder = tempfile.mkdtemp()
    try:
        with open(os.path.join(folder, "00-research.md"), "w", encoding="utf-8") as fh:
            fh.write("# Research\n\n" + "\n".join(NOTES_ONLY) + "\n")
        report = ns.check_content_folder(folder, "2026-11-27")
    finally:
        shutil.rmtree(folder)
    assert report["blocking"] is True
    assert len(report["issues"]) == 3
    assert report["issues"][0].startswith("00-research.md:3: ")
    assert "**Result: HOLD.**" in report["markdown"]


def test_pass_with_real_source():
    assert ns.notes_only_lines(MUST_PASS[0]) == []
    assert ns.notes_only_lines(MUST_PASS[1]) == []
    assert ns.notes_only_lines(MUST_PASS[5]) == []


def test_pass_negation_and_coverage_refs():
    for line in MUST_PASS[2:5]:
        assert ns.notes_only_lines(line) == [], line


# Round-1 class R3: notes-only citations written in other shapes still HOLD.
BYPASSES = [
    "- Steele rehab — as reported in story-history.md",
    "- Steele rehab (from Nov 24 00-research.md)",
    "- Horton out until mid-2027 — source: story-history.md, never re-checked",
    "- Horton out until mid-2027 — Source: story-history.md; check mlb_roster.py later",
    "- Horton out until mid-2027 — source: [notes](https://github.com/fangearhq-boop/content-pipeline/blob/main/Cubs/story-history.md)",
    "- King unsigned (from previous day research)",
]


def test_notes_only_bypass_shapes_still_hold():
    for line in BYPASSES:
        assert len(ns.notes_only_lines(line)) == 1, line


# Round-1 class R4: coverage/style/process notes and named outlets are not notes-only citations.
COVERAGE_LINES = [
    "- NOTE: Story arc closed per Nov 14 story history (\"no further follow-ups needed\").",
    "- OMIT age per prior pipeline convention",
    "- Suzuki market per The Athletic's Mitch Bannon (cited in Nov 15 story history)",
    "| opening=allcaps_lead | 0.717 (large) | No ALL CAPS at tweet start (reversal from prior pipeline) |",
    "- King deal reported by ESPN (Passan), Nov 29; earlier story-history said unsigned",
]


def test_coverage_and_named_outlet_lines_pass():
    for line in COVERAGE_LINES:
        assert ns.notes_only_lines(line) == [], line


def test_no_research_files_is_not_a_hold():
    folder = tempfile.mkdtemp()
    try:
        report = ns.check_content_folder(folder, "2026-11-27")
    finally:
        shutil.rmtree(folder)
    assert report == {"markdown": report["markdown"], "blocking": False, "issues": []}


BOOT = textwrap.dedent("""
    import runpy, socket, sys, urllib.request
    def _no_net(*a, **k):
        raise OSError("network blocked in tests")
    urllib.request.urlopen = _no_net
    socket.create_connection = _no_net
    socket.socket.connect = _no_net
    sys.argv = ["verify-facts.py", "--niche", "Cubs", "2026-11-27", "--facts"]
    runpy.run_path(SCRIPT, run_name="__main__")
""")


def _run_verify_facts(research_line):
    """Run verify-facts --niche Cubs on a temp copy; return (exit code, log, output).

    mlb_roster.py is copied because claim-patterns.py imports it; the post has
    no roster, rotation or injury claim, and sockets are blocked."""
    root = tempfile.mkdtemp()
    try:
        shutil.copytree(os.path.join(ROOT, "_engine", "scripts"), os.path.join(root, "_engine", "scripts"),
                        ignore=shutil.ignore_patterns("__pycache__", ".gemini-key", "*.json"))
        niche = os.path.join(root, "Cubs")
        os.makedirs(niche)
        for name in ("niche-config.yaml", "claim-patterns.py", "mlb_roster.py", "notes_sources.py"):
            shutil.copy(os.path.join(HERE, name), niche)
        folder = os.path.join(niche, "cubs-content-2026-11-27")
        os.makedirs(folder)
        with open(os.path.join(folder, "00-daily-brief.md"), "w", encoding="utf-8") as fh:
            fh.write("# Brief\n\n### STORY 1: Wrigley Press Conference\n**Tier:** 2\n")
        with open(os.path.join(folder, "03-social-posts-x.md"), "w", encoding="utf-8") as fh:
            fh.write("### STORY 1: Wrigley Press Conference\n\n```\nPress conference at Wrigley today. #Cubs\n```\n")
        with open(os.path.join(folder, "01-research-notes.md"), "w", encoding="utf-8") as fh:
            fh.write(research_line + "\n")
        script = os.path.join(root, "_engine", "scripts", "verify-facts.py")
        boot = os.path.join(root, "boot.py")
        with open(boot, "w", encoding="utf-8") as fh:
            fh.write(f"SCRIPT = {script!r}\n" + BOOT)
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
        result = subprocess.run([sys.executable, boot], capture_output=True, text=True,
                                encoding="utf-8", errors="replace", env=env, timeout=120)
        log_path = os.path.join(folder, "06-fact-check-log.md")
        assert os.path.isfile(log_path), result.stdout + result.stderr
        with open(log_path, encoding="utf-8") as fh:
            log = fh.read()
    finally:
        shutil.rmtree(root)
    return result.returncode, log, result.stdout + result.stderr


def test_verify_facts_loads_notes_checker_and_holds():
    """End to end: verify-facts --niche Cubs exits 2 on a notes-only source, 0 on a real one."""
    code, log, out = _run_verify_facts(
        "- **Source cited:** Pipeline-status.md Nov 24 entry confirms the press conference")
    assert code == 2, out
    assert "## Notes Files Are Not Sources (2026-11-27)" in log
    assert "01-research-notes.md:1: only source is a pipeline notes file -> HOLD" in log
    assert "Notes-file source HOLD. Do not mark this fact-check PASS." in out

    code, log, out = _run_verify_facts(
        "- **Source cited:** https://www.mlb.com/cubs/news (Nov 30) confirms the press conference")
    assert code == 0, out
    assert "## Notes Files Are Not Sources (2026-11-27)" in log
    assert "-> HOLD" not in log
