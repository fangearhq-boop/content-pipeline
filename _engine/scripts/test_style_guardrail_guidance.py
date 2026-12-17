"""Style guardrail guidance (GS-92, d468): Cubs drafting guidance puts caps only
on claim-free words and never applies insights that reward caps on claims,
counts, absolutes or countdown hooks.

Offline; reads repo files only. Expected values are literals.
Run: python -m pytest _engine/scripts/test_style_guardrail_guidance.py
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BRAND_VOICE = ROOT / "Cubs" / "brand-voice.md"
BRAND_GUIDE = ROOT / "Cubs" / "brand-guide.md"
STORY_ANALYSIS = ROOT / "_engine" / "references" / "format-story-analysis.md"
PIPELINE_STATUS = ROOT / "Cubs" / "pipeline-status.md"
RESEARCH_PLAYBOOK = ROOT / "Cubs" / "research-playbook.md"
# Counts written as digits or as words (literal list, not imported).
_N = (r"(?:\d+\+?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|"
      r"twelve|a few|several)")
# has_stat precedents must not be deadline day/hour counts or roster counts.
DEADLINE_OR_ROSTER_COUNT = re.compile(
    rf"\b{_N}[- ](?:days?|hours?)\b|\b{_N} starters\b", re.I)
# Countdown hook in a recommended example: "N days/hours/weeks until/left/away".
COUNTDOWN_HOOK = re.compile(
    rf"\b{_N} (?:days?|hours?|weeks?|months?) (?:until|till|to go|left|away)\b",
    re.I)

# Caps allowed inside recommended examples: claim-free label, league and stat
# abbreviations, and the CT time-format example. Literal, not imported.
EXAMPLE_CAPS_OK = {"FINAL", "NL", "ERA", "OPS", "BA", "PM", "CT", "MLB"}
NEGATIVE_MARKERS = ("does NOT sound like",)
CAPS = re.compile(r"\b[A-Z][A-Z']*[A-Z]\b")


def _read(path):
    return path.read_text(encoding="utf-8")


def _example_texts(text):
    """Every recommended example: fenced blocks and double-quoted strings,
    except on lines marked as negative examples."""
    # Plain and language-tagged fences (```text, ```markdown, ...).
    out = re.findall(r"```[^\n`]*\n(.*?)```", text, flags=re.S)
    for line in text.splitlines():
        if any(m in line for m in NEGATIVE_MARKERS):
            continue
        out.extend(re.findall(r'"([^"\n]*)"', line))
    return out


# C1 (class: caps on claims in any recommended example)
def test_cubs_caps_examples_are_claim_free():
    for path in (BRAND_VOICE, BRAND_GUIDE):
        text = _read(path)
        assert "only on claim-free words" in text, path.name
        for example in _example_texts(text):
            caps = set(CAPS.findall(example))
            assert caps <= EXAMPLE_CAPS_OK, (path.name, example, caps)


def test_example_scanner_catches_fenced_and_quoted_caps():
    # Oracle for the scanner itself: hand-built text with known bad examples.
    text = 'x "That\'s SIX starters." y\n```\nHis FIRST outing\n```\n'
    found = set().union(*(set(CAPS.findall(e)) for e in _example_texts(text)))
    assert found == {"SIX", "FIRST"}


# C2
def test_caps_count_examples_removed():
    for path in (BRAND_VOICE, BRAND_GUIDE):
        text = _read(path)
        assert "SEVENTEEN strikeouts" not in text, path.name
        assert "FOURTEEN strikeouts" not in text, path.name
        assert "FIRST spring outing" not in text, path.name


def test_no_countdown_hook_allowance():
    text = _read(BRAND_VOICE)
    assert "is only acceptable if paired with a specific story angle" not in text
    assert "**No countdown or deadline hooks**" in text


# C2 / Codex F2 (research playbook): countdowns are banned outright, no
# news-hook exception.
def test_research_playbook_bans_countdowns_without_exception():
    text = _read(RESEARCH_PLAYBOOK)
    assert "without a real news hook" not in text
    assert "even with a news hook (d468)" in text


# N2: recommended examples never carry a countdown hook.
def test_cubs_examples_have_no_countdown_hook():
    for path in (BRAND_VOICE, BRAND_GUIDE):
        for example in _example_texts(_read(path)):
            assert not COUNTDOWN_HOOK.search(example), (path.name, example)


def test_example_scanner_catches_tagged_fences_and_countdowns():
    # Oracle: a language-tagged fence is scanned, and a plain fenced
    # countdown is caught. Literal expected values.
    text = "```text\nHis FIRST outing\n```\n```\nThree days until Opening Day\n```\n"
    examples = _example_texts(text)
    found = set().union(*(set(CAPS.findall(e)) for e in examples))
    assert found == {"FIRST"}
    assert [bool(COUNTDOWN_HOOK.search(e)) for e in examples] == [False, True]
    for hook in ("12 days until pitchers report", "24 hours left to sign",
                 "Two weeks away from Opening Day"):
        assert COUNTDOWN_HOOK.search(hook), hook
    for ok in ("He threw 7 shutout innings", "a 3.21 ERA over 185 IP"):
        assert not COUNTDOWN_HOOK.search(ok), ok


# C3
def test_story_analysis_guardrail_present():
    text = _read(STORY_ANALYSIS)
    assert "Apply the style guardrail (d468) FIRST." in text
    assert "Never apply anything in `withheld_findings`." in text
    assert ("Never apply an insight that rewards caps, emphasis or absolutes on numbers, "
            "counts, status, time or deadline words, or countdown hooks") in text
    assert "record it as `withheld (d468)` and do not use it." in text
    assert "Caps and emphasis go only on claim-free words" in text
    assert ("Never count days or hours to a deadline, never a roster count "
            "(\"N starters\")") in text
    assert ("This guardrail outranks the rule that a `significant_findings` entry "
            "overrides brand voice.") in text
    # The guardrail comes before any finding is listed as applied.
    assert text.index("Apply the style guardrail (d468) FIRST.") < text.index(
        "Only then list each remaining `significant_findings` entry")


# C4 (count-independent so the routine's daily rewrite can add entries)
def test_pipeline_status_has_no_applied_caps_winner():
    text = _read(PIPELINE_STATUS)
    lines = [line for line in text.splitlines() if "has_allcaps=True" in line]
    assert lines
    for line in lines:
        assert "WITHHELD (d468)" in line, line
        assert "✅" not in line, line
        assert "never applied" not in line, line
    assert "ALL CAPS MID-TWEET" not in text
    for line in text.splitlines():
        if "has_stat=True" in line:
            assert not DEADLINE_OR_ROSTER_COUNT.search(line), line


# N1: the has_stat precedent check catches hour counts, hyphenated day
# counts and spelled-out roster counts, not just "N days" / "N starters".
def test_deadline_or_roster_count_oracle():
    for bad in ("12 days", "99+ days", "3 starters", "24 hours left",
                "45-day window", "five starters", "Five Starters"):
        assert DEADLINE_OR_ROSTER_COUNT.search(bad), bad
    for ok in ("Stats in every tweet.", "12-10, 3.21 ERA, 185 IP",
               "$75-90M", "day or hour counts to a deadline and roster counts"):
        assert not DEADLINE_OR_ROSTER_COUNT.search(ok), ok
