"""Controlled ``post_type`` for ``stories[].x_posts[]`` in 07-content-data.json.

The registry is owned by cubs-x-bot (``lanes.py``), which validates the value
again when it reads the brief. This module only decides what the compiler is
allowed to write:

* The value comes ONLY from an explicit ``[POST_TYPE: <value>]`` tag on its
  own line INSIDE the post's own ``` fence (where the Cubs posts already keep
  ``[POSTING WINDOW: ...]``). One story-level scan with one fence rule decides
  ownership, and the value is attached only to the post whose compiled text is
  identical to that fence's compiled text, so ownership is never guessed.
* Nothing is inferred from post text or from the free-text ``tweet_type``
  (d491: no roster / injury / transaction classifier).
* A tag anywhere else (outside a fence, mid-line, malformed) is removed from
  the tweet text and warned; any such problem in a story leaves EVERY post of
  that story untyped. Two different tags in one fence: warned, naming them.
* A missing tag means no ``post_type`` key (the reader treats that as
  ``brief_news``). An unregistered, wrong-case, non-string or never-emitted
  value is dropped (key omitted, post kept) and warned once per distinct value.
  Nothing here ever fails the brief.

See ``_engine/post-types.md``.
"""

import re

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

# A well-formed tag: alone on its line, optionally wrapped in ** on both sides.
_TAG_LINE_RE = re.compile(
    r'^[ \t]*(\*\*)?\[POST_TYPE:[ \t]*([^\[\]\n]*?)[ \t]*\](?(1)\*\*)[ \t]*$',
    re.IGNORECASE | re.MULTILINE)
# Any other POST_TYPE marker (inline, nested brackets, no colon, unterminated):
# removed through the LAST ']' on its line (or to end of line when there is
# none), with a ** wrapper only when it is balanced around the marker.
_TAG_ANY_RE = re.compile(
    r'(\*\*)?\[[ \t]*POST[ _-]?TYPE\b(?:[^\n]*\](?(1)\*\*)|[^\n\]]*$)',
    re.IGNORECASE | re.MULTILINE)
# Body of a CLOSED ``` fence, opener at line start. This one rule decides
# which post a tag belongs to (see typed_fences); an unclosed fence owns nothing.
_FENCE_RE = re.compile(r'^[ \t]*```[^\n]*\n(.*?)```', re.MULTILINE | re.DOTALL)

_SHOW_MAX = 40
_SHOW_VALUES = 3


def show(value):
    """Bounded repr for diagnostics."""
    r = repr(value)
    return r if len(r) <= _SHOW_MAX else r[:_SHOW_MAX] + '...'


def _scan(text):
    """Return [(value_or_None, fence_index_or_None)] for every tag in text.

    value is None for a malformed / inline tag. fence_index is None when the
    tag is outside every fence.
    """
    spans = [(m.start(1), m.end(1)) for m in _FENCE_RE.finditer(text)]

    def fence_of(pos):
        for i, (s, e) in enumerate(spans):
            if s <= pos < e:
                return i
        return None

    hits, covered = [], []
    for m in _TAG_LINE_RE.finditer(text):
        hits.append((m.group(2), fence_of(m.start(2))))
        covered.append((m.start(), m.end()))
    for m in _TAG_ANY_RE.finditer(text):
        if any(s <= m.start() < e for s, e in covered):
            continue
        hits.append((None, fence_of(m.start())))
    return hits


def strip_tags(text):
    """Remove every POST_TYPE tag (well-formed lines first, then any rest)."""
    return _TAG_ANY_RE.sub('', _TAG_LINE_RE.sub('', text or ''))


def typed_fences(body):
    """[(fence_body, raw_value)] for each closed fence in one ``### STORY``
    body that holds exactly one distinct well-formed tag. The value is not
    validated against the registry here (``sanitize_x_posts`` does that).
    Callers must assign nothing for the story when ``story_diagnostics``
    reports any problem."""
    body = body or ''
    fences = [m.group(1) for m in _FENCE_RE.finditer(body)]
    per_fence = {}
    for value, fence in _scan(body):
        if value is not None and fence is not None:
            per_fence.setdefault(fence, set()).add(value)
    return [(fences[i], next(iter(vals))) for i, vals in sorted(per_fence.items()) if len(vals) == 1]


def story_diagnostics(story_id, body):
    """Warnings for every tag in one ``### STORY`` body that is not honored
    for placement reasons (outside a fence, malformed, or conflicting)."""
    out = []
    per_fence = {}
    for value, fence in _scan(body or ''):
        if value is None:
            out.append(f"Story {story_id}: malformed or inline POST_TYPE tag removed and ignored")
        elif fence is None:
            out.append(f"Story {story_id}: POST_TYPE tag {show(value)} is outside the post's ``` fence; ignored")
        else:
            per_fence.setdefault(fence, set()).add(value)
    for values in per_fence.values():
        if len(values) > 1:
            vals = sorted(values)
            shown = ', '.join(show(v) for v in vals[:_SHOW_VALUES])
            if len(vals) > _SHOW_VALUES:
                shown += f' (+{len(vals) - _SHOW_VALUES} more)'
            out.append(f"Story {story_id}: conflicting POST_TYPE tags {shown} in one post; ignored")
    return out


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
