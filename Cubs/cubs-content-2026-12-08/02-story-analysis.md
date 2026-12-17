# Story Analysis — 2026-12-08

---

### Insights applied

**Findings read (6, ordered by effect size descending):**

1. `posting_window=morning_06_12` — LOSER (Cliffs delta 0.708, large) → **Applied: ZERO morning posts. All 6 slots placed in evening_18_24 window (6–11 PM CT).** This is the strongest single finding and has been consistently applied. No morning posting regardless of story urgency.

2. `hashtag_count=0` — LOSER (delta 0.702, large) → **Applied: Every tweet has at least 1 hashtag.** (Supporting finding; primary action driven by finding #3 below.)

3. `hashtag_count=1` — WINNER (delta 0.702, large) → **CONFLICT WITH BRAND VOICE — OVERRIDDEN.** Brand voice mandates exactly 3 hashtags per tweet. This finding directly contradicts that rule with large effect size (n=38 winner vs. n=9 loser, p=0.0012). Per pipeline rules: `significant_findings` overrides brand-voice prescriptions it directly contradicts. **Applied: Every tweet uses exactly 1 hashtag (#Cubs only).** This override has been in place since at least Day 22 of a consecutive run per story-history. Conflict flagged here per audit requirement.

4. `posting_window=evening_18_24` — WINNER (delta 0.60, large) → **Applied: All 6 posts scheduled in 6–11 PM CT window.** Evening median impressions: 5,014.5 vs. 1,227 outside window. All slots placed in this window.

5. `content_type=recap_longform` — WINNER (delta 0.586, large) → **Applied: Story 6 is explicitly recap_longform.** The nightly digest format has been a consistent element of this pipeline's lockout coverage. Finding confirms it should continue.

6. `has_allcaps` — WINNER (delta 0.537, large) → **Applied: Every tweet uses ALL CAPS on 1–2 key words for emphasis.** Not as openers (opening=allcaps_lead was a LOSER in earlier findings from Dec. 4 — that finding is not in today's significant_findings but the Dec. 4 story-history documented it; treated as still-valid guidance). ALL CAPS applied mid-tweet only.

**No findings absent from today's list that were previously significant:** `has_stat` and `len_260+` appeared in prior days' findings but are absent today (did not clear all three gates this run). Not acting on them as quantitative drivers, but keeping stats in tweets for brand voice consistency.

**Significant findings were NOT empty** — all 6 applied as described above. No fallback to brand-voice defaults needed for the finding-driven dimensions.

---

### Series context

`off_day=true` per Cubs/_data/series-context.json. No Cubs game today or series starting today. `is_series_start_today=false`. No Series Preview slot needed. Lean into offseason lockout angles, prospect news, and roster analysis per research-playbook.md slow-day strategy.

---

### STORY 1: MLB Lockout Day 7 — One Week, No Path Forward

**Tier:** 1 (Lead)
**Angle:** The one-week milestone of the MLB lockout with zero talks, zero progress, and ESPN's Passan saying there's "no path to compromise." This is the most newsworthy angle of Day 7 — it's not just another day of stalemate, it's the first weekly accounting of a siege that could threaten the 2027 season.
**Hook:** "One week. No talks. No path. The 2027 season is now in genuine doubt."
**Stats:** $519M MLBPA war chest; ~110 days to 2027 Opening Day
**Rival jab:** None — lockout content is about MLB-wide stakes, not division rivals
**ALL CAPS candidate:** "ONE WEEK" or "ZERO" — mid-tweet for maximum punch
**Brand voice:** Bold/Urgency tone (Breaking stalemate + deadline approaching)
**Posting time:** 6:00 PM CT

---

### STORY 2: Minor League Rule 5 Draft — TOMORROW (Dec. 9)

**Tier:** 2
**Angle:** The minor league Rule 5 Draft happens tomorrow, online. It's the last transaction-related event that CAN happen during the lockout. Cubs' farm is protected (Wiggins + McCullough on 40-man pre-lockout) — but other teams will be scanning unprotected players. This is the Cubs' final proactive offseason move window until the CBA is settled.
**Hook:** Countdown — it's tomorrow. Cubs did their homework, farm is buttoned up.
**Stats:** 2 arms protected (Wiggins, McCullough)
**ALL CAPS candidate:** "TOMORROW" — builds urgency
**Brand voice:** Informative tone. Stat-backed reassurance to fans.
**Posting time:** 7:00 PM CT

---

### STORY 3: Arozarena Still Frozen — Cubs' Biggest Hole Waits

**Tier:** 2
**Angle:** Randy Arozarena — arguably the best corner OF on the market — is still unsigned and content to wait out however long this lockout takes. The Cubs desperately need a corner OF (Suzuki gone, Happ in FA, Shaw/Ramirez are depth, not starters). Multiple sources project the Cubs as a landing spot. Every day of lockout is a day closer to Arozarena landing somewhere else OR to his market increasing.
**Hook:** "The Cubs need a left fielder. The best one on the market is frozen." 
**Stats:** Arozarena projection: 5yr/$97.5M. Sato (.306/.383/.609, 39 HRs) locked. The other corner is a hole.
**ALL CAPS candidate:** "FROZEN" — same word used effectively Dec. 7 for Happ, works again for Arozarena
**Brand voice:** Bold/Passionate — fans are waiting and frustrated
**Posting time:** 8:00 PM CT
**Confidence note:** Projections used, not reported talks. Post as analysis.

---

### STORY 4: Brewers' Pre-Lockout Haul — NL Central Rival Watch

**Tier:** 3
**Angle:** The reigning World Series champions didn't sit still before the lockout hit. Brewers tendered all eligible players, signed Soroka ($16.5M), added Duran, extended Miller, and traded for Walker. FanGraphs says they "played to type." The Cubs committed $240M+ to unseat them — but the Brewers aren't making it easy.
**Hook:** "The team the Cubs are chasing didn't waste a minute." Division rival edge.
**Stats:** Soroka 1yr/$16.5M. Cubs $240M+. Brewers WS champs.
**ALL CAPS candidate:** "DIDN'T WAIT" or "LOCKED" — reinforce theme
**Brand voice:** Rival watch tone. Informative + competitive edge.
**Posting time:** 9:00 PM CT

---

### STORY 5: Moncada MiLB Signing — Low-Risk Depth Bet

**Tier:** 3
**Angle:** The Cubs quietly signed Yoan Moncada to a MiLB deal hours before the lockout — a low-risk, high-ceiling bet on a former Sox cornerstone. Only 41 games in 2026 (knee surgery) but the Chris Sale trade is part of Cubs history. Up to $3.25M. If healthy, he's insurance that lets Jed Hoyer trade Shaw or Ramirez for a starting pitcher.
**Hook:** Smart, quiet roster chess — not a headline splash but it matters.
**Stats:** 41 games in 2026, up to $3.25M, born Jan. 24, 1995 (age 32 in 2027)
**ALL CAPS candidate:** "LOCKED UP" or "QUIETLY" — different texture from the urgency posts
**Brand voice:** Informative/analytical. Cubs being smart depth-wise.
**Posting time:** 10:00 PM CT

---

### STORY 6: Nightly Recap Longform — Lockout Day 7 Digest

**Tier:** 2 (Recap)
**Content type:** recap_longform
**Angle:** Full Day 7 accounting: one-week stalemate, Passan's "no path to compromise," Rule 5 Draft tomorrow, Arozarena hanging, Moncada depth move, Cubs' incomplete but promising roster picture. The 2027 Cubs could be great — the lockout is making us wait longer to find out.
**Format:** X Premium long post, storytelling structure, section headers or bold lines
**Posting time:** 11:00 PM CT
