"""Tests for the optional controlled post_type on x_posts (GS-119).

Spec guarantees G1-G12 are in PR #32 under "## Spec (d436)". Expected values
are literals, never the helper under test. Runs under pytest OR standalone:
`python test_post_types.py`. No network.
"""

import copy
import importlib.util
import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "compile_content_data", os.path.join(_HERE, "compile-content-data.py"))
ccd = importlib.util.module_from_spec(_spec)  # type: ignore[arg-type]
_spec.loader.exec_module(ccd)  # type: ignore[union-attr]

import post_types  # noqa: E402  (compile-content-data put _HERE on sys.path)

_GOLDEN = os.path.join(_HERE, "..", "..", "Cubs", "cubs-content-2026-11-28")


def _brief():
    return {1: {'title': 'T', 'tier': 1, 'status': 'NEW STORY', 'angle': '',
                'tweet_type': '', 'posting_window': '7:00 AM CT'}}


def _x_md(*posts):
    """One story, **Post N** labels, each post body inside a ``` fence."""
    body = "\n\n".join(f"**Post 1{chr(65 + i)}**\n```\n{p}\n```\n" for i, p in enumerate(posts))
    return f"# X Posts\n\n### STORY 1: Test story\n\n{body}\n---\n"


def _run(md, brief=None):
    brief = brief or _brief()
    diag = []
    x_posts = ccd.parse_x_posts(md, brief, diag)
    data = ccd.assemble_json({}, "2026-12-01", brief, [], x_posts, {}, {}, {}, {},
                             post_type_diagnostics=diag)
    tweets = [t for s in data['stories'] for t in s['x_posts']]
    pt_warnings = [w for w in data['validation']['warnings'] if 'post_type' in w.lower()]
    # Class invariant (r2 B-2): a story with any placement warning carries no type.
    if any(w.startswith('Story ') for w in diag):
        assert all('post_type' not in t for t in tweets), (diag, tweets)
    return tweets, pt_warnings, data


def _compile(*posts, brief=None):
    tweets, warns, _ = _run(_x_md(*posts), brief)
    return tweets, warns


# G6
def test_enum_is_the_closed_literal_set():
    expected = {'history', 'stat_fact', 'countdown', 'fan_question', 'fan_poll',
                'reporter_quote', 'brief_news', 'recap_longform', 'article',
                'link_post', 'recap_reply'}
    assert set(post_types.POST_TYPES) == expected
    assert len(post_types.POST_TYPES) == 11
    assert 'official_transaction' not in post_types.POST_TYPES
    assert not post_types.is_emittable('official_transaction')


# G1
def test_no_tag_no_key():
    tweets, warns = _compile("Cubs win 5-3.\n\n#Cubs")
    assert len(tweets) == 1
    assert 'post_type' not in tweets[0]
    assert warns == []


def test_golden_cubs_brief_has_no_post_type():
    brief_md = open(os.path.join(_GOLDEN, "00-daily-brief.md"), encoding="utf-8").read()
    x_md = open(os.path.join(_GOLDEN, "03-social-posts-x.md"), encoding="utf-8").read()
    brief, schedule = ccd.parse_daily_brief(brief_md)
    diag = []
    x_posts = ccd.parse_x_posts(x_md, brief, diag)
    data = ccd.assemble_json({}, "2026-11-28", brief, schedule, x_posts, {}, {}, {}, {},
                             post_type_diagnostics=diag)
    tweets = [t for s in data['stories'] for t in s['x_posts']]
    assert len(tweets) > 0
    assert sum(1 for t in tweets if 'post_type' in t) == 0
    assert diag == []
    assert not any('post_type' in w.lower() for w in data['validation']['warnings'])


def test_committed_json_without_field_stays_valid():
    with open(os.path.join(_GOLDEN, "07-content-data.json"), encoding="utf-8") as f:
        data = json.load(f)
    before = copy.deepcopy(data)
    assert post_types.sanitize_x_posts(data['stories']) == []
    assert data == before


# G2
def test_recap_longform_tag_kept_and_stripped():
    tweets, warns = _compile("Cubs 5, Cards 3. Busch homered.\n[POST_TYPE: recap_longform]\n#Cubs")
    t = tweets[0]
    assert t['post_type'] == 'recap_longform'
    assert t['text'] == "Cubs 5, Cards 3. Busch homered.\n\n#Cubs"
    assert t['char_count'] == len("Cubs 5, Cards 3. Busch homered.\n\n#Cubs")
    assert warns == []


# G3
def test_unknown_value_dropped_and_logged_once():
    tweets, warns = _compile("[POST_TYPE: hot_take]\nOne.", "[POST_TYPE: hot_take]\nTwo.",
                             "[POST_TYPE: hot_take]\nThree.")
    assert [t['text'] for t in tweets] == ["One.", "Two.", "Three."]
    assert all('post_type' not in t for t in tweets)
    assert len(warns) == 1
    assert "'hot_take'" in warns[0]


# G4
def test_official_transaction_dropped():
    tweets, warns = _compile("[POST_TYPE: official_transaction]\nCubs option X to Iowa.")
    assert 'post_type' not in tweets[0]
    assert tweets[0]['text'] == "Cubs option X to Iowa."
    assert len(warns) == 1 and "'official_transaction'" in warns[0]


# G5
def test_brief_news_preserved():
    tweets, warns = _compile("[POST_TYPE: brief_news]\nNews item.")
    assert tweets[0]['post_type'] == 'brief_news'
    assert warns == []


# G7
def test_tweet_type_never_classified():
    brief = _brief()
    brief[1]['tweet_type'] = 'Daily recap digest (recap_longform format)'
    md = ("### STORY 1: S\n\n**Post 1A**\n[TYPE: Game recap / longform]\n```\nCubs won.\n```\n\n"
          "**Post 1B**\n```\nPlain post.\n```\n---\n")
    tweets, warns, _ = _run(md, brief)
    assert tweets[0]['tweet_type'] == 'Game recap / longform'
    assert tweets[1]['tweet_type'] == 'Daily recap digest (recap_longform format)'
    assert all('post_type' not in t for t in tweets)
    assert warns == []


# G8 (+ F3: conflict warning names the actual values)
def test_case_nonstring_and_conflicting_dropped():
    tweets, warns = _compile("[POST_TYPE: RECAP_LONGFORM]\nA.")
    assert 'post_type' not in tweets[0]
    assert tweets[0]['text'] == "A."
    assert len(warns) == 1 and "'RECAP_LONGFORM'" in warns[0]

    # a conflict anywhere in a story leaves every post of that story untyped
    tweets, warns = _compile("[POST_TYPE: article]\nA.",
                             "[POST_TYPE: official_transaction]\n[POST_TYPE: hot_take]\nB.")
    assert all('post_type' not in t for t in tweets)
    assert [t['text'] for t in tweets] == ["A.", "B."]
    assert len(warns) == 1 and 'conflicting' in warns[0]
    assert "'hot_take'" in warns[0] and "'official_transaction'" in warns[0]
    stories = [{'x_posts': [{'post_type': ['article']}, {'post_type': None}]}]
    assert post_types.sanitize_x_posts(stories) == ["['article']", "None"]
    assert stories[0]['x_posts'] == [{}, {}]


# G9 (+ F4: input not mutated, rerun gives the same warnings)
def test_assemble_json_revalidates_without_mutating_input():
    brief = _brief()
    x_posts = {1: [
        {'label': 'a', 'text': 'a', 'char_count': 1, 'post_type': 'official_transaction'},
        {'label': 'b', 'text': 'b', 'char_count': 1, 'post_type': 'nope'},
        {'label': 'c', 'text': 'c', 'char_count': 1, 'post_type': 'article'},
    ]}
    before = copy.deepcopy(x_posts)
    runs = []
    for _ in range(2):
        data = ccd.assemble_json({}, "2026-12-01", brief, [], x_posts, {}, {}, {}, {})
        out = data['stories'][0]['x_posts']
        assert 'post_type' not in out[0]
        assert 'post_type' not in out[1]
        assert out[2]['post_type'] == 'article'
        runs.append([w for w in data['validation']['warnings'] if 'post_type' in w])
    assert len(runs[0]) == 2
    assert runs[0] == runs[1]
    assert x_posts == before


# G10 (class F1: tag ownership) - honored only inside the post's own fence,
# in every extractor layout; anywhere else: no type, tag stripped, warned.
def test_tag_honored_inside_fence_in_every_layout():
    bare = "### STORY 1: S\n\n```\nRecap night.\n[POST_TYPE: recap_longform]\n```\n---\n"
    labeled = "### STORY 1: S\n\n**Post 1A**\n```\n**[POST_TYPE: recap_longform]**\nRecap night.\n```\n---\n"
    lang = "### STORY 1: S\n\n```text\nRecap night.\n[POST_TYPE: recap_longform]\n```\n---\n"
    for md in (bare, labeled, lang):
        tweets, warns, _ = _run(md)
        assert len(tweets) == 1, md
        assert tweets[0]['post_type'] == 'recap_longform', md
        assert tweets[0]['text'] == "Recap night.", md
        assert warns == [], md


def test_tag_outside_fence_never_assigned():
    # name -> (markdown, exact ordered tweet texts)
    cases = {
        'after unlabeled fence': (
            "### STORY 1: S\n\n```\nHello Cubs fans\n```\n[POST_TYPE: recap_longform]\n---\n",
            ["Hello Cubs fans"]),
        'before unlabeled fence': (
            "### STORY 1: S\n\n[POST_TYPE: recap_longform]\n```\nHello Cubs fans\n```\n---\n",
            ["Hello Cubs fans"]),
        'between two fences': (
            "### STORY 1: S\n\n```\nHello Cubs fans\n```\n[POST_TYPE: article]\n```\nSecond post\n```\n---\n",
            ["Hello Cubs fans", "Second post"]),
        'above each label': (
            "### STORY 1: S\n\n[POST_TYPE: history]\n**Post 1A**\n```\nHello Cubs fans\n```\n"
            "[POST_TYPE: article]\n**Post 1B**\n```\nSecond post\n```\n---\n",
            ["Hello Cubs fans", "Second post"]),
        'unfenced single post': (
            "### STORY 1: S\n\nHello Cubs fans\n[POST_TYPE: recap_longform]\n---\n",
            ["Hello Cubs fans"]),
        'after the --- separator': (
            "### STORY 1: S\n\n```\nHello Cubs fans\n```\n---\n[POST_TYPE: article]\n",
            ["Hello Cubs fans"]),
    }
    for name, (md, texts) in cases.items():
        tweets, warns, _ = _run(md)
        assert [t['text'] for t in tweets] == texts, (name, [t['text'] for t in tweets])
        assert all('post_type' not in t for t in tweets), name
        assert warns and all('outside' in w for w in warns), (name, warns)


def test_mixed_fence_layout_never_mis_assigns():
    # r2 Codex trigger: ```text fence + bare fence, tag between them. The
    # code-block extractor pairs these fences differently (pre-existing text
    # issue, follow-up); post_type must still be assigned to nothing.
    md = ("### STORY 1: S\n\n```text\nFirst.\n```\n[POST_TYPE: article]\nOutside note.\n"
          "```\nSecond.\n```\n---\n")
    tweets, warns, _ = _run(md)
    assert all('post_type' not in t for t in tweets)
    assert any('outside' in w for w in warns)
    # Valid tags inside each fence of a mixed layout: assigned only where the
    # post text is exactly that fence's text; otherwise ignored + warned.
    md2 = ("### STORY 1: S\n\n```text\nFirst.\n[POST_TYPE: article]\n```\n"
           "```\nSecond.\n[POST_TYPE: history]\n```\n---\n")
    tweets, warns, _ = _run(md2)
    for t in tweets:
        if 'post_type' in t:
            assert (t['text'], t['post_type']) in {("First.", "article"), ("Second.", "history")}, t
    for v in ("'article'", "'history'"):
        assigned = any(t.get('post_type') == v.strip("'") for t in tweets)
        warned = any(v in w and 'does not match' in w for w in warns)
        assert assigned or warned, (v, tweets, warns)


def test_two_labeled_fences_each_get_their_own_tag():
    md = ("### STORY 1: S\n\n**Post 1A**\n```\nHello Cubs fans\n[POST_TYPE: history]\n```\n"
          "[POSTING WINDOW: 7:00 AM CT]\n\n**Post 1B**\n```\nSecond post\n[POST_TYPE: article]\n```\n---\n")
    tweets, warns, _ = _run(md)
    assert [(t['text'], t.get('post_type')) for t in tweets] == [
        ("Hello Cubs fans", "history"), ("Second post", "article")]
    assert warns == []


# G11 (class F2: tag text never leaks into the tweet or its count)
def test_malformed_or_inline_tag_removed_whole():
    body_280 = "x" * 280
    tweets, warns, data = _run(_x_md(f'[POST_TYPE: ["article"]]\n{body_280}'))
    assert tweets[0]['text'] == body_280
    assert tweets[0]['char_count'] == 280
    assert 'post_type' not in tweets[0]
    assert data['validation']['errors'] == []
    assert len(warns) == 1 and 'malformed or inline' in warns[0]

    # r2 siblings: space before the outer ], and a marker with no colon
    for marker in ('[POST_TYPE: ["article"] ]', '[POST_TYPE article]', '[post-type: article]'):
        tweets, warns, data = _run(_x_md(f'{marker}\n{body_280}'))
        assert tweets[0]['text'] == body_280, marker
        assert tweets[0]['char_count'] == 280, marker
        assert 'post_type' not in tweets[0], marker
        assert data['validation']['errors'] == [], marker
        assert len(warns) == 1 and 'malformed or inline' in warns[0], marker

    tweets, warns, _ = _run(_x_md("Go **Cubs** win [POST_TYPE: article] today"))
    assert tweets[0]['text'] == "Go **Cubs** win  today"
    assert 'post_type' not in tweets[0]
    assert len(warns) == 1

    # balanced bold wrapper goes with the marker; a neighbour's bold stays
    tweets, _, _ = _run(_x_md("Go **[POST_TYPE: article]** now"))
    assert tweets[0]['text'] == "Go  now"
    tweets, _, _ = _run(_x_md("**Cubs**[POST_TYPE: article] win"))
    assert tweets[0]['text'] == "**Cubs** win"

    tweets, _, _ = _run(_x_md("Unclosed [POST_TYPE: article\nnext line"))
    assert tweets[0]['text'] == "Unclosed \nnext line"
    assert 'post_type' not in tweets[0]


# G12 (F5: diagnostics are bounded)
def test_diagnostics_bounded():
    huge = "z" * 5000
    tweets, warns = _compile(f"[POST_TYPE: {huge}]\nA.")
    assert 'post_type' not in tweets[0]
    assert len(warns) == 1
    assert len(warns[0]) < 120
    # r2 D2: many oversized conflicting values in one fence -> one bounded warning
    tags = "\n".join(f"[POST_TYPE: {c * 5000}]" for c in "abcde")
    tweets, warns = _compile(f"{tags}\nB.")
    assert 'post_type' not in tweets[0]
    assert len(warns) == 1 and '(+2 more)' in warns[0]
    assert len(warns[0]) < 250
    # r2 D1: distinct values sharing a long prefix are both reported
    p = "q" * 60
    tweets, warns = _compile(f"[POST_TYPE: {p}1]\nC.", f"[POST_TYPE: {p}2]\nD.", f"[POST_TYPE: {p}1]\nE.")
    assert len(warns) == 2


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for fn in fns:
        fn()
        print(f"PASS  {fn.__name__}")
    print(f"\nAll {len(fns)} tests passed.")
