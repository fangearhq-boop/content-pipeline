"""Controlled ``post_type`` for ``stories[].x_posts[]`` in 07-content-data.json.

The registry is owned by cubs-x-bot (``lanes.py``), which validates the value
again when it reads the brief. This module only decides what the compiler is
allowed to write:

* The value comes ONLY from an explicit ``[POST_TYPE: <value>]`` tag on its
  own line INSIDE the post's own ``` fence (where the Cubs posts already keep
  ``[POSTING WINDOW: ...]``). Types are assigned only when the story's posts
  map 1:1, in order, onto its closed fences (post i's text == fence i's
  compiled text); otherwise nothing in that story is typed.
* Nothing is inferred from post text or from the free-text ``tweet_type``
  (d491: no roster / injury / transaction classifier).
* Only whole-line tags are ever removed from text, so claim text never
  changes. A whole-line tag outside a fence, or two different tags in one
  fence: warned, story left untyped. Any other POST_TYPE-like marker is never
  repaired: the post that contains it is withheld with a validation error, and
  the story is left untyped.
* A missing tag means no ``post_type`` key (the reader treats that as
  ``brief_news``). An unregistered, wrong-case, non-string or never-emitted
  value is dropped (key omitted, post kept) and warned once per distinct value.
  Nothing here ever fails the brief.

See ``_engine/post-types.md``.
"""

import re
import unicodedata

# Closed enum. Must match cubs-x-bot lanes.py literally; do not add values here
# without the matching cubs-x-bot change.
POST_TYPES = frozenset({
    'history',
    'stat_fact',
    'countdown',
    'fan_question',
    'fan_poll',
    'reporter_quote',
    'brief_news',
    'recap_longform',
    'article',
    'link_post',
    'recap_reply',
})

# Registered elsewhere but never emitted by this pipeline (game-monitor owns
# official transactions; XRN Dec 1 12:19 PM MT).
NEVER_EMIT = frozenset({'official_transaction'})

# The ONLY recognised form: a whole line that is just the tag (optionally
# **-wrapped). Removing it deletes that whole line and nothing else, so claim
# text can never change.
_TAG_LINE_RE = re.compile(
    r'^[ \t]*(\*\*)?\[POST_TYPE:[ \t]*([^\[\]\n]*?)[ \t]*\](?(1)\*\*)[ \t]*(?:\n|$)',
    re.IGNORECASE | re.MULTILINE)
# Anything that looks like a POST_TYPE marker (checked on NFKC text, so
# fullwidth / no-colon / `_` / `S` / spaced variants all count). Never
# repaired: a post that still contains one after whole-line removal is withheld.
_MARKER_RE = re.compile(r'\[[\s*]*POST[\W_]{0,3}TYPE', re.IGNORECASE)
# Body of a CLOSED ``` fence, opener at line start. One rule for ownership; an
# unclosed fence owns nothing.
_FENCE_RE = re.compile(r'^[ \t]*```[^\n]*\n(.*?)```', re.MULTILINE | re.DOTALL)

_SHOW_MAX = 40
_SHOW_VALUES = 3


def show(value):
    """Bounded repr for diagnostics."""
    r = repr(value)
    return r if len(r) <= _SHOW_MAX else r[:_SHOW_MAX] + '...'


def strip_tags(text):
    """Delete every whole-line tag; nothing else is ever removed."""
    return _TAG_LINE_RE.sub('', text or '')


def has_marker(text):
    """True if POST_TYPE-like text remains (after whole-line tag removal)."""
    return bool(_MARKER_RE.search(unicodedata.normalize('NFKC', text or '')))


def story_tags(story_id, body):
    """Analyse one ``### STORY`` body.

    Returns (issues, fences): ``fences`` is [(fence_body, value_or_None)] for
    every closed fence in order; ``issues`` lists every placement problem
    (tag outside a fence, conflicting tags in one fence, any other
    POST_TYPE-like marker). Callers must type nothing in a story with issues.
    Values are not checked against the registry here (sanitize_x_posts does).
    """
    body = body or ''
    matches = list(_FENCE_RE.finditer(body))
    per_fence = [set() for _ in matches]
    issues = []
    for m in _TAG_LINE_RE.finditer(body):
        pos = m.start(2)
        idx = next((i for i, f in enumerate(matches) if f.start(1) <= pos < f.end(1)), None)
        if idx is None:
            issues.append(f"Story {story_id}: POST_TYPE tag {show(m.group(2))} is outside "
                          f"the post's ``` fence; story left untyped")
        else:
            per_fence[idx].add(m.group(2))
    for values in per_fence:
        if len(values) > 1:
            vals = sorted(values)
            shown = ', '.join(show(v) for v in vals[:_SHOW_VALUES])
            if len(vals) > _SHOW_VALUES:
                shown += f' (+{len(vals) - _SHOW_VALUES} more)'
            issues.append(f"Story {story_id}: conflicting POST_TYPE tags {shown} in one post; "
                          f"story left untyped")
    if has_marker(strip_tags(body)):
        issues.append(f"Story {story_id}: POST_TYPE marker that is not a whole-line tag; "
                      f"story left untyped")
    fences = [(m.group(1), next(iter(v)) if len(v) == 1 else None)
              for m, v in zip(matches, per_fence)]
    return issues, fences


def is_emittable(value):
    """True only for an exact (case-sensitive) string in the registry."""
    return isinstance(value, str) and value in POST_TYPES and value not in NEVER_EMIT


def sanitize_x_posts(stories):
    """Drop every unemittable ``post_type`` in place.

    Returns the distinct dropped values (bounded reprs), first-seen order.
    Callers that must not mutate their input pass copies of the tweet dicts.
    """
    dropped, seen = [], set()
    for story in stories or []:
        for tweet in story.get('x_posts') or []:
            if not isinstance(tweet, dict) or 'post_type' not in tweet:
                continue
            value = tweet['post_type']
            if is_emittable(value):
                continue
            del tweet['post_type']
            key = repr(value)  # dedupe on the full value, display bounded
            if key not in seen:
                seen.add(key)
                dropped.append(show(value))
    return dropped
