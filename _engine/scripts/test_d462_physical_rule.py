"""Pending-physical rule (d462): long-form prompts state a pending physical,
short X posts may put the player on the team, and the fact check does not
flag that wording but does flag a long-form piece that omits the physical.

Offline; reads repo files only. Expected values are literals.
Run: python -m pytest _engine/scripts/test_d462_physical_rule.py
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
REFS = ROOT / "_engine" / "references"
ARTICLES = REFS / "format-articles.md"
FACEBOOK = REFS / "format-facebook-posts.md"
X_POSTS = REFS / "format-x-posts.md"
ENGINE_SKILL = ROOT / "_engine" / "SKILL.md"
FACT_CHECK = ROOT / "_engine" / "skills" / "fact-check" / "SKILL.md"
ERROR_TAXONOMY = ROOT / "_engine" / "skills" / "fact-check" / "references" / "error-taxonomy.md"
BRAND_VOICE = ROOT / "Cubs" / "brand-voice.md"
BRAND_GUIDE = ROOT / "Cubs" / "brand-guide.md"

MARKER = "<!-- d462 -->"

LONG_RULE = (
    "**Pending a physical (d462):** when a signing, trade or agreement is reported "
    "as agreed but pending a physical, the body must say so (for example \"agreed to "
    "a two-year deal, pending a physical\"). Once the physical is passed or the club "
    "announces the deal, drop the qualifier."
)

SHORT_RULE = (
    "**Pending a physical (d462):** a short X text post may put the player on the "
    "team for an agreed deal that is pending a physical (for example \"[Player] is a "
    "[team member]\" or \"[Player] joins the [team]\"). The qualifier is optional on "
    "short posts: do not require it, and do not flag or rewrite a short post for "
    "leaving it out. Long-form content states the physical (see the Facebook "
    "long-form and Articles formats)."
)

FACTCHECK_RULE = (
    "**Pending a physical (d462):** for a deal reported as agreed but pending a "
    "physical, do not hold, flag or correct wording that puts the player on the team "
    "(for example \"[Player] is a [team member]\" or \"[Player] joins the [team]\"), "
    "in any format. Do flag a long-form piece (article, Facebook long-form post, long "
    "post or recap) that omits a known pending physical, and add \"pending a "
    "physical\" to its body. Once the physical is passed or the club announces the "
    "deal, the qualifier is not required."
)


def _read(path):
    return path.read_text(encoding="utf-8")


def _section(text, start, end):
    """Text from the line that starts with `start` to the next line starting with `end`."""
    i = text.index("\n" + start) + 1
    j = text.index("\n" + end, i) + 1
    return text[i:j]


def _marked_lines(text, rule):
    return [line for line in text.splitlines() if MARKER in line and rule in line]


# G1: every long-form prompt carries the rule, marker on the same line.
@pytest.mark.parametrize(
    "path", [ARTICLES, FACEBOOK], ids=["format-articles", "format-facebook-posts"]
)
def test_long_form_rule_present(path):
    assert len(_marked_lines(_read(path), LONG_RULE)) == 1, path.name


def test_facebook_rule_is_in_long_form_block():
    block = _section(_read(FACEBOOK), "#### Long-Form Post", "#### Image Caption")
    assert len(_marked_lines(block, LONG_RULE)) == 1


def test_skill_steps_7_and_9_carry_long_form_rule():
    text = _read(ENGINE_SKILL)
    assert len(_marked_lines(text, LONG_RULE)) == 2
    step7 = _section(text, "## Step 7: Facebook Posts", "## Step 8: Image Concepts")
    step9 = _section(text, "## Step 9: Articles", "## Step 10: Fact-Check")
    assert len(_marked_lines(step7, LONG_RULE)) == 1
    assert len(_marked_lines(step9, LONG_RULE)) == 1


# G2: short X posts may put the player on the team; nothing short requires the qualifier.
def test_short_form_allows_on_team_wording():
    assert len(_marked_lines(_read(X_POSTS), SHORT_RULE)) == 1
    step6 = _section(_read(ENGINE_SKILL), "## Step 6: X/Twitter Posts", "## Step 7: Facebook Posts")
    assert len(_marked_lines(step6, SHORT_RULE)) == 1


def test_short_form_does_not_require_qualifier():
    x_text = _read(X_POSTS)
    step6 = _section(_read(ENGINE_SKILL), "## Step 6: X/Twitter Posts", "## Step 7: Facebook Posts")
    caption = _section(_read(FACEBOOK), "#### Image Caption", "## Post Schedule Summary")
    for text in (x_text, step6, caption):
        assert LONG_RULE not in text
        assert "the body must say so" not in text


# G3 + G4: the fact check does not flag on-the-team wording and flags a long-form omission.
def test_fact_check_rule_present():
    assert len(_marked_lines(_read(FACT_CHECK), FACTCHECK_RULE)) == 1
    step10 = _section(_read(ENGINE_SKILL), "## Step 10: Fact-Check", "## Step 11:")
    assert len(_marked_lines(step10, FACTCHECK_RULE)) == 1
    assert "do not hold, flag or correct wording that puts the player on the team" in FACTCHECK_RULE
    assert "Do flag a long-form piece" in FACTCHECK_RULE


# G5: Cubs wording lives in brand-voice.md.
def test_cubs_brand_voice_examples():
    section = _section(_read(BRAND_VOICE), "## Signings Pending a Physical (d462)", "## Hashtag Rules")
    assert MARKER in section
    assert '"Trevor Rogers is a Cub."' in section
    assert '"Trevor Rogers joins the Cubs."' in section
    assert "The qualifier is optional on X" in section
    assert ('"Trevor Rogers agreed to a five-year, $120 million deal with the Cubs, '
            'pending a physical."') in section


# G6: class sweep. No physical guidance outside a d462 block in the prompt files.
SCANNED = [
    ARTICLES, FACEBOOK, X_POSTS,
    REFS / "format-daily-brief.md", REFS / "format-research-notes.md",
    REFS / "format-story-analysis.md", REFS / "format-image-concepts.md",
    ENGINE_SKILL, FACT_CHECK, ERROR_TAXONOMY, BRAND_VOICE, BRAND_GUIDE,
]


def _stray_physical_lines(text):
    stray, in_block = [], False
    for line in text.splitlines():
        if not line.strip():
            in_block = False
            continue
        if MARKER in line:
            in_block = True
        if re.search(r"physical", line, re.I) and not in_block and "d462" not in line:
            stray.append(line)
    return stray


@pytest.mark.parametrize("path", SCANNED, ids=[p.relative_to(ROOT).as_posix() for p in SCANNED])
def test_no_physical_guidance_outside_d462_blocks(path):
    assert _stray_physical_lines(_read(path)) == [], path.name


def test_stray_scanner_oracle():
    # Hand-built text: one marked block, one stray line after a blank line.
    text = (
        "<!-- d462 --> rule about a physical\n"
        "- continued physical note\n"
        "\n"
        "Never say signed before the physical.\n"
    )
    assert _stray_physical_lines(text) == ["Never say signed before the physical."]
