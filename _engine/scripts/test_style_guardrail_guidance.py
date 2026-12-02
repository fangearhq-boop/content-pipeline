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
    out = re.findall(r"```\n(.*?)```", text, flags=re.S)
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
            assert not re.search(r"\d+\+? days|\d starters", line), line
