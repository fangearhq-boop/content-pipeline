# Cubs Story Analysis — 2026-11-29

---

### Series context

`off_day: true`. No game today (confirmed by series-context.json). No series-preview slot needed. Content leans into offseason moves, CBA urgency, and rival watch per pipeline instructions for off days.

---

### Insights applied

**Source:** `Cubs/_data/insights.json` generated_at=2026-11-29T08:30:00.252689+00:00 | measured_tweet_count: 56 (inferred from hashtag_count finding n values) | significant_findings: 11

All 11 findings consumed and actioned:

1. `content_type=recap_longform` WINNER (delta=0.875, large)
   - Action: Story 5 is a recap_longform offseason digest (9:30 PM CT). No game today, so this is an offseason state-of-the-roster recap rather than a nightly game recap. Format retained — longest-form post (~900 chars) in evening slot.

2. `len_bucket=260+` WINNER (delta=0.728, large)
   - Action: All 5 tweets targeted at 260-280 chars. See char counts in 03-social-posts-x.md.

3. `posting_window=evening_18_24` WINNER (delta=0.698, large)
   - Action: Stories 3/4/5 assigned to 6:30/8:00/9:30 PM CT (all within 18:00-24:00 CT window). 3 of 5 posts in evening.

4. `has_score=True` WINNER (delta=0.664, large)
   - Action: Off day — not applicable. No score to include.

5. `posting_window=morning_06_12` LOSER (delta=0.641, large) — winner=not_morning_06_12
   - Action: 0 morning posts. No Tier 1 breaking news warrants morning exception today (Sato OFFICIAL is a confirmation of a Nov 27 event, not same-morning breaking news). First post at 1:15 PM CT.

6. `hashtag_count=1` WINNER (delta=0.615, large)
   - Action: **OVERRIDE** brand-voice.md "Exactly 3 hashtags" rule. 1 hashtag (#Cubs) used on all posts. 19th consecutive day of this override. Signal remains robust (large effect size, consistent across 19 days).
   - **Conflict note:** brand-voice.md states "Exactly 3 hashtags per tweet (hard requirement)" and niche-config.yaml schedules confirm 3-hashtag expectation. significant_findings directly contradicts this. Per pipeline instructions: "a `significant_findings` entry overrides any brand-voice prescription it directly contradicts." Override justified and documented.

7. `has_allcaps` WINNER (delta=0.566, large)
   - Action: ALL CAPS applied to 1-2 key words in tweet bodies (not as openers — see finding #5 for allcaps_lead LOSER in prior snapshots).

8. `has_stat` WINNER (delta=0.561, large)
   - Action: Stats included in every tweet: .306/.383/.609 (Sato), 3.26 ERA/185 IP (King), 12-10/159 K, etc.

9. `content_type=brief` LOSER (delta=0.5, large) — winner=not_brief
   - Action: All posts are substantive multi-paragraph posts. No single-sentence or one-paragraph tweets.

10. `len_bucket=140-200` LOSER (delta=0.5, large) — winner=not_140-200
    - Action: No tweets in 140-200 char range. All tweets either 260+ or (for Story 5 recap_longform) >280.

11. `posting_window=midday_12_18` LOSER (delta=0.422, medium) — winner=not_midday_12_18
    - Action: Stories 1-2 assigned to 1:15/3:45 PM CT (midday LOSER window) — Tier 1 unavoidable exceptions. Stories 3/4/5 in evening (WINNER window). Minimized to 2 midday posts, same as yesterday.

---

### STORY 1: Teruaki Sato OFFICIAL
**Hook:** Physical cleared. It's real now. Triple Crown winner in a Cubs uniform.
**Angle:** Informative confirmation post. Lead with the OFFICIAL status (different from yesterday's "agreed terms" framing for Itoh). Stats front-loaded: .306/.383/.609, 39 HR in 2026. Add the press conference angle — Monday intro = this is HAPPENING.
**Tone:** Excited/informative. Facts-first, not hyped.
**Key stat to lead:** .306/.383/.609 — give the full slash line, it's remarkable.

---

### STORY 2: CBA 2-Day Countdown
**Hook:** 48 hours. No deal expected.
**Angle:** Urgency post. MLB federal lawsuit angle adds something new. Cubs are protected (Rogers/Sato/Itoh) but King window is closing. The story is: Cubs raced the clock and mostly won — but the last piece is at risk.
**Tone:** Bold, urgent. Not panic — the Cubs already secured the core. But the King door might slam shut.
**Key stat:** 99 days (last lockout length) is a useful reference.

---

### STORY 3: Michael King Race vs. Clock
**Hook:** Best starter still available. 2 days left. Mets in the lead.
**Angle:** Stakes are clear — if King goes to Mets, Cubs' rotation opens with Itoh/Assad/+. FanGraphs median projection = $100M/4yr. Industry insider says lands by end of week = this weekend. CBA kills the window Tuesday.
**Tone:** Bold take. Cubs need him. State that directly.
**Key stat:** 12-10, 3.26 ERA, 185 IP — career year. And he beat the Cubs in the Wild Card Series last year.

---

### STORY 4: NL Central Bold Take
**Hook:** Brewers won the World Series in 2026. The Cubs are going to win it in 2027.
**Angle:** Stakes post. Brewers won — but lost Bauers, their best bat. Cardinals in full teardown. Cubs just spent $240M. The balance of power in this division is shifting RIGHT NOW, in real time.
**Tone:** Maximum bold. This is the 50% passionate/humor side of the content mix. Direct challenge.
**Key stat:** $240M in one week. Bauers gone. Cardinals traded Arenado/Contreras.

---

### STORY 5: Offseason Recap Longform
**Hook:** In case you missed Cubs news this weekend.
**Angle:** Digest format per recap_longform instruction. Cover Rogers/Sato OFFICIAL, Itoh pending, CBA 2 days, King still out there. Clean, scannable. Use bullet-style formatting.
**Tone:** Informative but with Cubs energy. This is the night closer.
**Length target:** ~850-950 chars (X Premium long post)
