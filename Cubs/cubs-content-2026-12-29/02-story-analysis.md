# Story Analysis — 2026-12-29

## Story 1: Sanchez signing
- Angle: lockout-proof minors move; stat hook = strikeout rate. Tier 2. Single evening slot.

### Insights applied
- Snapshot `generated_at` 2026-12-17 (12 days stale). 11 significant findings read, strongest first:
  - len_bucket=260+ winner: NOT applied (would be padding; tweet is under 260).
  - posting_window=evening_18_24 winner: APPLIED (6:00 PM CT).
  - has_allcaps winner: APPLIED ("SIGNED", "STRIKEOUTS").
  - has_emoji_first_line winner: APPLIED (🔥 lead).
  - content_type=recap_longform winner: no recap today (nothing to recap; filler).
  - len_bucket=<140 loser: APPLIED (not short).
  - has_stat winner: APPLIED (167 K in 133 1/3 IP).
  - hashtag_count=1 winner / 0 loser: NOT applied — conflicts with prompt's hard "exactly 3 hashtags" rule; prompt followed. Flag for owner.
  - content_type=x_article / posting_window=morning loser: n/a / APPLIED (no morning slot).
  - None of the rest changed drafts.

### Series context
- Snapshot `series-context.json` generated 2026-12-17 (stale): off_day=true, no series. Consistent with lockout offseason. No series-preview slot.

### Conflicts flagged
- Prompt "3 hashtags" vs insights hashtag_count=1.
- Snapshots (insights/series) not refreshed since 12-17 — game-monitor writer may be stalled.
