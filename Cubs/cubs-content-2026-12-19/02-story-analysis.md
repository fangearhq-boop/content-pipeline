# Story Analysis — 2026-12-19
## Stories
1. Signing window rejected — bold/ALL CAPS lead, emoji first line, evening slot.
2. Prospects top 30 — stat-bearing (55 OFP, 23 HR, No. 1), farm angle for off day.
3. Nightly recap — recap_longform (strongest content-type winner).

### Insights applied
Snapshot generated 2026-12-17T08:30Z (stale ~2 days; game-monitor snapshot not updated for 12/18–19). 11 findings read:
- len_bucket=260+ (d=0.77): recap 943 chars; post 1 is ~269; post 2 is under 260 (~250) due to 280 cap — accepted.
- posting_window=evening_18_24 (0.75): all slots 6 PM+.
- has_allcaps (0.74): "THE UNION SAID NO", "NEW TOP-30".
- has_emoji_first_line (0.69): all three lead with emoji.
- content_type=recap_longform (0.69): included.
- len_bucket=<140 loser: no short posts.
- has_stat (0.46): numbers in each post.
- hashtag_count=1 winner (0.46): 1 hashtag (#Cubs) per post. CONFLICT with prompt rule "exactly 3 hashtags" — insights override per prompt precedence; same as 12/18.
- content_type=x_article loser: n/a. posting_window=morning loser: no morning posts.

### Series context
off_day=true, is_series_start_today=false, series=null (snapshot dated 12-17). No series-preview slot.
