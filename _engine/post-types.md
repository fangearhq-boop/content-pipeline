# `post_type` on `x_posts` (optional, controlled)

`compile-content-data.py` may write an optional `post_type` on each
`stories[].x_posts[]` item in `07-content-data.json`. cubs-x-bot owns the
registry (`lanes.py`) and validates the value again when it reads the brief.

## Closed enum
`history`, `stat_fact`, `countdown`, `fan_question`, `fan_poll`,
`reporter_quote`, `brief_news`, `recap_longform`, `article`, `link_post`,
`recap_reply`. Source of truth in this repo: `POST_TYPES` in
`_engine/scripts/post_types.py`. Change it only together with cubs-x-bot.

`official_transaction` is never emitted: game-monitor owns official
transactions.

## How a value gets set
Only from an explicit tag on its own line INSIDE the post's own ``` fence in
`03-social-posts-x.md` (the same place the Cubs posts keep
`[POSTING WINDOW: ...]`):

    ```
    Cubs 5, Cards 3. ...
    [POSTING WINDOW: 9:30 PM CT]
    [POST_TYPE: recap_longform]
    #Cubs
    ```

The tag is removed from the tweet text and from `char_count`. Nothing is
inferred: the free-text `tweet_type` / `**Type:**` line is never read for this,
and there is no roster, injury or transaction classifier (d491). When unsure,
leave the tag out.

## Drop rule
- No tag: no `post_type` key. cubs-x-bot reads a missing field as `brief_news`.
- A tag outside a fence (above a label, before or after a fence, after `---`),
  a mid-line or malformed tag, or two different tags in one fence: the tag
  text is removed, no `post_type` is set, and the compiler adds a warning.
- Unregistered, wrong case (`RECAP_LONGFORM`), non-string, empty or
  `official_transaction`: the key is omitted, the post is kept, and the
  compiler adds one `validation.warnings` line per distinct bad value.
- The brief never fails because of `post_type`. `assemble_json` re-checks
  every tweet dict (on copies), so no path can write an unregistered value.

## Known limit
Other scripts that read the markdown directly (`verify-facts.py`,
`validate-content.py`, the PostPlanner export, the dashboard's no-JSON
fallback) do not strip the tag yet, so a tag inside the fence counts toward
their character checks. Tracked as a follow-up.
