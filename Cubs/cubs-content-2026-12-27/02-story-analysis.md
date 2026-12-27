# Story Analysis — 2026-12-27

## Story 1: Payroll check-in
- Angle: stat-led payroll space vs. tax line; hook = rotation arm needed, CBA uncertainty is the kicker.
- Tier 2. Single evening slot.

### Insights applied
- Snapshot `generated_at` 2026-12-17 (10 days stale; game-monitor snapshot hasn't refreshed). 11 significant findings read; strongest first:
  - len_bucket=260+ winner (large): NOT applied — hard ≤280 cap fine, but padding to 260+ would be manufactured; post is 229 chars. Flagged.
  - posting_window=evening_18_24 winner: APPLIED (6:00 PM CT).
  - has_allcaps winner: APPLIED ("PAYROLL CHECK").
  - has_emoji_first_line winner: APPLIED (💰 lead).
  - content_type=recap_longform winner: no recap today (no fresh news to recap; would be filler).
  - len_bucket=<140 loser: APPLIED (not short).
  - has_stat winner: APPLIED ($224.75M, $247M).
  - hashtag_count=1 winner / 0 loser: NOT applied — directly conflicts with the prompt's hard "exactly 3 hashtags, #Cubs first" rule. Prompt rule followed; flag for owner to reconcile (12-18/21/23 runs used 1 hashtag).
  - content_type=x_article: n/a (text only).
  - Remaining findings read; none changed drafts.

### Series context
- Snapshot `series-context.json` generated 2026-12-17 (stale): off_day=true, is_series_start_today=false, no series. Consistent with offseason/lockout: no games today. No series-preview slot. Off-day lean: roster/payroll/lockout.

### Conflicts flagged
- Prompt "3 hashtags" vs insights hashtag_count=1 (see above).
