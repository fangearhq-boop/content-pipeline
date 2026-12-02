"""Cubs notes files hold narrative and style only (d468, GS-91, spec G1-G7).

Run: python -m pytest _engine/scripts/test_check_notes_no_facts.py

Offline. Fact lines are hand-written or copied from the Nov 27, 28 and 30, 2026
Cubs incidents; every expected value is a literal, not output of the guard.
"""
import importlib.util
import os
import re

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

_spec = importlib.util.spec_from_file_location("check_notes_no_facts", os.path.join(HERE, "check_notes_no_facts.py"))
guard = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guard)

# The header, written out by hand (not taken from the guard).
HEADER_LINES = (
    "> NARRATIVE AND STYLE ONLY. These notes record what we covered and when, the angle, "
    "tier, format and posting slot. They are never evidence for a fact.",
    "> No roster, injury, IL, contract, transaction, rotation, count, record or status fact "
    "goes here. Facts come from verified sources each run (MLB Stats API via "
    "Cubs/mlb_roster.py and Cubs/mlb_schedule.py, or an article cited in that run).",
    "> `python _engine/scripts/check_notes_no_facts.py` fails when a fact-shaped line is added.",
)
HEADER = "\n".join(HEADER_LINES)


def _read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


# G1
def test_repo_cubs_notes_files_are_clean(capsys):
    assert guard.main([]) == 0
    for rel in ("Cubs/story-history.md", "Cubs/pipeline-status.md"):
        problems, header_ok = guard.scan_text(rel, _read(rel))
        assert header_ok is True, rel
        assert problems == [], (rel, problems[:3])


# G2: (line, a kind it must be flagged as). Kinds are literals.
FACT_LINES = [
    ("Cubs have ZERO confirmed starters for 2027.", "roster/rotation"),
    ("That's SIX starters", "roster/rotation"),
    ("Assad the only internal arm", "roster/rotation"),
    ("Cubs at 34/40 spots", "roster/rotation"),
    ("Steele rehabbing TJ", "injury/IL"),
    ("Horton placed on the 60-day IL", "injury/IL"),
    ("Ben Brown out for the season", "injury/IL"),
    ("Ben Brown (cervical spine surgery Nov 9)", "injury/IL"),
    ("Ryan Yarbrough signed with the Cubs", "transaction"),
    ("Itoh agreed to terms", "transaction"),
    ("Kelly traded to Cleveland", "transaction"),
    ("Austin released", "transaction"),
    ("Miller was DFA'd", "transaction"),
    ("Orze claimed off waivers", "transaction"),
    ("Rogers deal worth $120M", "money"),
    ("Sato 6yr pact", "N-year deal"),
    ("a five-year pact", "N-year deal"),
    ("Teruaki Sato is a Cub", "availability status"),
    ("Michael King is still a free agent", "availability status"),
    ("Michael King (12-10, 3.26 ERA, 185 IP) still unsigned", "availability status"),
    ("Michael King is still out there", "availability status"),
    ("The Cubs are OUT on Michael King", "availability status"),
    ("King: 3.26 ERA, 185 IP, 4.3 WAR in 2026", "stat line"),
    ("Triple Crown winner (.306/.383/.609, 39 HR)", "stat line"),
    ("Cubs 9, Pirates 3", "stat line"),
    ("Cubs record 88-74, 2 games back", "record/standing"),
    ("TWENTY-FOUR HOURS until the lockout: 1 day left", "countdown"),
    ("Kaima Taira to Toronto Blue Jays", "team move"),
    ("PCA wins NL MVP", "result/award"),
    # Round-1 class R2 (guard gaps), lines found in the first reduction or by reviewers.
    ("Michael King Opt-Out Clock Is Now Running", "transaction"),
    ("Bregman Enters June on 11-Game Hitting Streak", "stat line"),
    ("Horton Building Toward 30+ Starts", "stat line"),
    ("Bregman has 7 hits", "stat line"),
    ("Cubs are 88–74", "stat line"),
    ("The 6th starter is Wiggins", "roster/rotation"),
    ("Cabrera penciled in as SP3", "roster/rotation"),
    ("Imanaga back in 2027", "roster/rotation"),
    ("Off day — CBA lockout eve", "roster/rotation"),
]


@pytest.mark.parametrize("line,kind", FACT_LINES)
def test_flags_each_fact_kind(line, kind):
    assert kind in guard.fact_kinds(line), (line, guard.fact_kinds(line))


# G3
NARRATIVE_LINES = [
    "- covered 2026-11-30: Michael King | NEW DEVELOPMENT | tier 2 | X Text Post, 6:30 PM CT",
    "- covered 2026-11-29: CBA | FOLLOW UP | tier 1 to 2 | X Text Post, 3:45 PM CT",
    "## 2026-11-30 (OFF DAY)",
    "- 5 stories | 5 X posts | JSON valid | Fact-check PASS (3 MEDIUM flags)",
    "- **Date:** 2026-11-30 (Monday — Off day.)",
    "- covered: Teruaki Sato | CBA | Michael King | Ryan Yarbrough | Offseason recap longform",
    # Round-1 class R8: neutral event labels pass...
    "- covered 2026-07-28: Trade Deadline | FOLLOW UP | tier 1 | X Text Post, 7:00 AM CT",
    "- covered 2026-11-20: Signing preview | NEW STORY | tier 2 | X Text Post",
    "- covered 2026-06-20: Injury coverage | FOLLOW UP | tier 2 | X Text Post",
    "- covered 2026-07-04: Game recap: Cardinals vs Cubs | tier 1 | X Text Post, 9:30 AM CT",
]


# ...but a claim next to a neutral label is still caught.
@pytest.mark.parametrize("line,kind", [
    ("- covered 2026-07-28: Trade Deadline — Skubal deal looming", "transaction"),
    ("- covered 2026-11-20: Signing preview — Sato signed", "transaction"),
    ("- covered 2026-06-20: Injury coverage — Brown out for the season", "injury/IL"),
])
def test_neutral_label_does_not_hide_a_claim(line, kind):
    assert kind in guard.fact_kinds(line)


@pytest.mark.parametrize("line", NARRATIVE_LINES)
def test_passes_narrative_lines(line):
    assert guard.fact_kinds(line) == []


# G4
def test_missing_header_fails(tmp_path, capsys):
    p = tmp_path / "story-history.md"
    p.write_text("# History\n\n- covered 2026-11-30: Michael King | tier 2\n", encoding="utf-8")
    assert guard.main([str(p)]) == 1
    assert "missing the NARRATIVE AND STYLE ONLY header" in capsys.readouterr().out


def test_header_lookalike_is_checked(tmp_path):
    lookalike = HEADER_LINES[0] + " Sato is a Cub."
    problems, header_ok = guard.scan_text("story-history.md", HEADER + "\n" + lookalike + "\n")
    assert header_ok is True
    assert len(problems) == 1 and problems[0][0] == 4


# Round-1 class R9: only the exact, ordered block near the top counts as the header.
def test_header_must_be_exact_ordered_block_near_top():
    title = "# Chicago Cubs Fan HQ — Story History\n\n"
    assert guard.scan_text("story-history.md", title + HEADER + "\n")[1] is True
    reordered = "\n".join([HEADER_LINES[1], HEADER_LINES[0], HEADER_LINES[2]])
    assert guard.scan_text("story-history.md", title + reordered + "\n")[1] is False
    split = "\n".join([HEADER_LINES[0], "", HEADER_LINES[1], HEADER_LINES[2]])
    assert guard.scan_text("story-history.md", title + split + "\n")[1] is False
    displaced = title + "\n" * 10 + HEADER + "\n"
    problems, ok = guard.scan_text("story-history.md", displaced)
    assert ok is False
    # Not exempt once displaced: "record" (13), "IL"/"transaction" (14), "added" (15).
    assert [p[0] for p in problems] == [13, 14, 15]


def test_fact_line_fails_main(tmp_path, capsys):
    p = tmp_path / "story-history.md"
    p.write_text(HEADER + "\n- covered 2026-11-30: Cubs have ZERO confirmed starters\n", encoding="utf-8")
    assert guard.main([str(p)]) == 1
    assert "story-history.md:4: fact-shaped (roster/rotation)" in capsys.readouterr().out


# G5
STYLE_LINE = ("  6. `has_stat=True` WINNER — delta=0.671 (large). Stats in every tweet: "
              "12-10/3.21 ERA/185 IP/$75-90M/12 days.")


def test_style_loop_exempt_only_in_pipeline_status():
    status = "# Cubs Pipeline Status\n" + HEADER + "\n" + STYLE_LINE + "\n"
    problems, _ = guard.scan_text("Cubs/pipeline-status.md", status)
    assert problems == []
    insights = ("# Cubs Pipeline Status\n" + HEADER + "\n## Insights Summary (x)\n"
                "- **Measured tweet count:** 58 (Rogers 5yr/$120M)\n## Pipeline Run Log\n"
                "- Rogers 5yr/$120M\n")
    problems, _ = guard.scan_text("Cubs/pipeline-status.md", insights)
    assert [p[0] for p in problems] == [8]
    problems, _ = guard.scan_text("Cubs/story-history.md", HEADER + "\n" + STYLE_LINE + "\n")
    assert len(problems) == 1


# Round-1 class R7: the exemption covers GS-92 style lines only, not coverage rows
# or run-log rows after an Insights section's next heading of any level.
def test_style_exemption_does_not_cover_coverage_or_run_log_rows():
    text = ("# Cubs Pipeline Status\n" + HEADER + "\n## Insights Summary (x)\n"
            "- `hashtag_count=1` WINNER\n### 2026-11-30 run log\n- King is unsigned\n"
            "- covered: King hook — King is unsigned | tier 2\n")
    problems, _ = guard.scan_text("Cubs/pipeline-status.md", text)
    assert [p[0] for p in problems] == [8, 9]


# G6: at #28 head 2475903 the file had 1235 "### STORY" headings over 200 distinct
# dates (git show 2475903:Cubs/story-history.md); sample dates spread across the year.
def test_story_history_keeps_every_covered_day():
    text = _read("Cubs/story-history.md")
    covered = re.findall(r"^- covered (\d{4}-\d\d-\d\d): ", text, re.M)
    assert len(covered) >= 1235
    assert len(set(covered)) >= 200
    for day in ("2026-03-13", "2026-05-13", "2026-07-04", "2026-10-08", "2026-11-14", "2026-11-30"):
        assert f"## {day}" in text and f"- covered {day}: " in text, day
    assert "### STORY" not in text
    assert "**Angle:**" not in text
    # Round-1 class R1: topics and slots kept where the old entry had them.
    assert "- covered 2026-11-30: Offseason Recap Longform | tier 2 | X Text Post recap_longform, 9:30 PM CT" in text
    assert "- covered 2026-07-04: Game recap: Cardinals vs Cubs | " in text
    assert text.count("topic withheld") <= 6


# G7
INSTRUCTIONS = {
    "_engine/SKILL.md": ["are never a source for a fact", "check_notes_no_facts.py", "- covered YYYY-MM-DD:"],
    "_engine/daily-runbook.md": ["are never a source for a fact", "check_notes_no_facts.py", "- covered YYYY-MM-DD:"],
    "_engine/CLAUDE.md": ["`pipeline-status.md` and `story-history.md` are never a source for a fact"],
    "_engine/skills/fact-check/SKILL.md": ["story-history.md, pipeline-status.md, earlier briefs and memory are never a source", "Cubs/notes_sources.py"],
    "Cubs/research-playbook.md": ["story-history.md, pipeline-status.md, earlier briefs and memory are never a source", "Cubs/notes_sources.py", "check_notes_no_facts.py"],
    "Cubs/api-reference.md": ["`story-history.md`, `pipeline-status.md`, an earlier brief"],
    "Cubs/AUTOMATION.md": ["are narrative and style only and are never a source for a fact"],
}


@pytest.mark.parametrize("rel", sorted(INSTRUCTIONS))
def test_instructions_name_notes_files_as_never_a_source(rel):
    text = _read(rel)
    for phrase in INSTRUCTIONS[rel]:
        assert phrase in text, (rel, phrase)
