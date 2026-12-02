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

CLAIM_FREE_EXAMPLE_CAPS = {"FINAL"}


def _read(path):
    return path.read_text(encoding="utf-8")


def _caps_rule_lines(text):
    return [line for line in text.splitlines() if "ALL CAPS" in line]


# C1
def test_cubs_caps_examples_are_claim_free():
    for path in (BRAND_VOICE, BRAND_GUIDE):
        text = _read(path)
        assert "only on claim-free words" in text, path.name
        lines = _caps_rule_lines(text)
        assert lines, path.name
        for line in lines:
            for quoted in re.findall(r'"([^"]*)"', line):
                caps = set(re.findall(r"\b[A-Z][A-Z']*[A-Z]\b", quoted))
                assert caps <= CLAIM_FREE_EXAMPLE_CAPS, (path.name, quoted, caps)


# C2
def test_caps_count_examples_removed():
    text = _read(BRAND_VOICE)
    assert "SEVENTEEN strikeouts" not in text
    assert "FOURTEEN strikeouts" not in text


# C3
def test_story_analysis_guardrail_present():
    text = _read(STORY_ANALYSIS)
    assert "Never apply anything in `withheld_findings`." in text
    assert ("Never apply an insight that rewards caps, emphasis or absolutes on numbers, "
            "counts, status, time or deadline words, or countdown hooks") in text
    assert "record it as `withheld (d468)` and do not use it." in text
    assert "Caps and emphasis go only on claim-free words" in text


# C4
def test_pipeline_status_has_no_applied_caps_winner():
    lines = [line for line in _read(PIPELINE_STATUS).splitlines()
             if "has_allcaps=True" in line]
    assert len(lines) == 8
    for line in lines:
        assert "WITHHELD (d468)" in line, line
        assert "✅" not in line, line
    assert "ALL CAPS MID-TWEET" not in _read(PIPELINE_STATUS)
