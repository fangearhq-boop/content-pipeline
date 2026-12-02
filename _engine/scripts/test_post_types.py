"""Tests for the optional controlled post_type on x_posts (GS-119).

Spec guarantees G1-G9 are in PR #32 under "## Spec (d436)". Expected values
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
ccd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ccd)

import post_types  # noqa: E402  (compile-content-data put _HERE on sys.path)

_GOLDEN = os.path.join(_HERE, "..", "..", "Cubs", "cubs-content-2026-11-28")


def _brief():
    return {1: {'title': 'T', 'tier': 1, 'status': 'NEW STORY', 'angle': '',
                'tweet_type': '', 'posting_window': '7:00 AM CT'}}


def _x_md(*posts):
    """Build a one-story X-post markdown file with **Post N** labels."""
    body = "\n\n".join(f"**Post 1{chr(65 + i)}**\n{p}\n" for i, p in enumerate(posts))
    return f"# X Posts\n\n### STORY 1: Test story\n\n{body}\n---\n"


def _compile(*posts, brief=None):
    brief = brief or _brief()
    x_posts = ccd.parse_x_posts(_x_md(*posts), brief)
    data = ccd.assemble_json({}, "2026-12-01", brief, [], x_posts, {}, {}, {}, {})
    tweets = [t for s in data['stories'] for t in s['x_posts']]
    pt_warnings = [w for w in data['validation']['warnings'] if 'post_type' in w]
    return tweets, pt_warnings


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
    x_posts = ccd.parse_x_posts(x_md, brief)
    data = ccd.assemble_json({}, "2026-11-28", brief, schedule, x_posts, {}, {}, {}, {})
    tweets = [t for s in data['stories'] for t in s['x_posts']]
    assert len(tweets) > 0
    assert sum(1 for t in tweets if 'post_type' in t) == 0
    assert not any('post_type' in w for w in data['validation']['warnings'])


def test_committed_json_without_field_stays_valid():
    with open(os.path.join(_GOLDEN, "07-content-data.json"), encoding="utf-8") as f:
        data = json.load(f)
    before = copy.deepcopy(data)
    assert post_types.sanitize_x_posts(data['stories']) == []
    assert data == before


# G2
def test_recap_longform_tag_kept_and_stripped():
    tweets, warns = _compile("[POST_TYPE: recap_longform]\nCubs 5, Cards 3. Busch homered.\n\n#Cubs")
    t = tweets[0]
    assert t['post_type'] == 'recap_longform'
    assert t['text'] == "Cubs 5, Cards 3. Busch homered.\n\n#Cubs"
    assert 'POST_TYPE' not in t['text']
    assert t['char_count'] == len("Cubs 5, Cards 3. Busch homered.\n\n#Cubs")
    assert warns == []


def test_tag_inside_code_fence_and_bold_is_stripped():
    tweets, _ = _compile("```\nRecap night.\n```\n**[POST_TYPE: recap_longform]**")
    assert tweets[0]['post_type'] == 'recap_longform'
    assert tweets[0]['text'] == "Recap night."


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
    assert len(warns) == 1 and 'official_transaction' in warns[0]


# G5
def test_brief_news_preserved():
    tweets, warns = _compile("[POST_TYPE: brief_news]\nNews item.")
    assert tweets[0]['post_type'] == 'brief_news'
    assert warns == []


# G7
def test_tweet_type_never_classified():
    brief = _brief()
    brief[1]['tweet_type'] = 'Daily recap digest (recap_longform format)'
    tweets, warns = _compile("[TYPE: Game recap / longform]\nCubs won.", "Plain post.", brief=brief)
    assert tweets[0]['tweet_type'] == 'Game recap / longform'
    assert tweets[1]['tweet_type'] == 'Daily recap digest (recap_longform format)'
    assert all('post_type' not in t for t in tweets)
    assert warns == []


# G8
def test_case_nonstring_and_conflicting_dropped():
    tweets, warns = _compile("[POST_TYPE: RECAP_LONGFORM]\nA.",
                             "[POST_TYPE: article]\n[POST_TYPE: link_post]\nB.")
    assert all('post_type' not in t for t in tweets)
    assert [t['text'] for t in tweets] == ["A.", "B."]
    assert len(warns) == 2
    stories = [{'x_posts': [{'post_type': ['article']}, {'post_type': None}]}]
    assert len(post_types.sanitize_x_posts(stories)) == 2
    assert stories[0]['x_posts'] == [{}, {}]


# G9
def test_assemble_json_revalidates():
    brief = _brief()
    x_posts = {1: [
        {'label': 'a', 'text': 'a', 'char_count': 1, 'post_type': 'official_transaction'},
        {'label': 'b', 'text': 'b', 'char_count': 1, 'post_type': 'nope'},
        {'label': 'c', 'text': 'c', 'char_count': 1, 'post_type': 'article'},
    ]}
    data = ccd.assemble_json({}, "2026-12-01", brief, [], x_posts, {}, {}, {}, {})
    out = data['stories'][0]['x_posts']
    assert 'post_type' not in out[0]
    assert 'post_type' not in out[1]
    assert out[2]['post_type'] == 'article'
    assert len([w for w in data['validation']['warnings'] if 'post_type' in w]) == 2


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for fn in fns:
        fn()
        print(f"PASS  {fn.__name__}")
    print(f"\nAll {len(fns)} tests passed.")
