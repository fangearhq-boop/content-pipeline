"""Controlled ``post_type`` for ``stories[].x_posts[]`` in 07-content-data.json.

The registry is owned by cubs-x-bot (``lanes.py``), which validates the value
again when it reads the brief. This module only decides what the compiler is
allowed to write:

* The value comes ONLY from an explicit ``[POST_TYPE: <value>]`` tag in the
  X-post markdown. Nothing is inferred from post text or from the free-text
  ``tweet_type`` (d491: no roster / injury / transaction classifier).
* A missing tag means no ``post_type`` key (the reader treats that as
  ``brief_news``).
* An unregistered, wrong-case, non-string or ambiguous value is dropped (key
  omitted, post kept) and reported once per distinct value. It is never
  written through and never fails the brief.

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

# Optional ** bold wrapper, like the other inline metadata tags.
POST_TYPE_TAG_RE = re.compile(r'\*?\*?\[POST_TYPE:\s*([^\]]*)\]\*?\*?', re.IGNORECASE)

# Sentinel for "two different tags on one post".
AMBIGUOUS = '<conflicting POST_TYPE tags>'


def extract_post_type_tag(text):
    """Return (raw_value_or_None, text_without_tags).

    ``raw_value`` is the stripped tag value, ``AMBIGUOUS`` when the post
    carries two different values, or None when there is no tag. It is not
    validated here; ``is_emittable`` / ``sanitize_x_posts`` do that.
    """
    text = text or ''
    values = [m.group(1).strip() for m in POST_TYPE_TAG_RE.finditer(text)]
    stripped = POST_TYPE_TAG_RE.sub('', text)
    if not values:
        return None, stripped
    if len(set(values)) > 1:
        return AMBIGUOUS, stripped
    return values[0], stripped


def is_emittable(value):
    """True only for an exact (case-sensitive) string in the registry."""
    return isinstance(value, str) and value in POST_TYPES and value not in NEVER_EMIT


def sanitize_x_posts(stories):
    """Drop every unemittable ``post_type`` in place.

    Returns the list of distinct dropped values (as ``repr`` strings), in
    first-seen order, so the caller can log each one once.
    """
    dropped = []
    for story in stories or []:
        for tweet in story.get('x_posts') or []:
            if not isinstance(tweet, dict) or 'post_type' not in tweet:
                continue
            value = tweet['post_type']
            if is_emittable(value):
                continue
            del tweet['post_type']
            key = repr(value)
            if key not in dropped:
                dropped.append(key)
    return dropped
