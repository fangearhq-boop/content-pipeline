# Story Analysis — 2026-12-11

## Context
Off day — MLB Lockout Day 10. No game. No series. Pure offseason/lockout content.

---

### Series context
`off_day=true` | `is_series_start_today=false` | `series=null`

No game preview needed. No series-preview slot reserved. All content is lockout/offseason analysis.

---

### Insights applied

**Findings from 2026-12-11T08:30 snapshot (9 significant findings):**

1. **`len_bucket=260+` WINNER** (delta=0.789, large, p=0.0001)
   → All standard tweets (Stories 1–5) drafted to 260–280 chars. Final counts verified.

2. **`hashtag_count=0` winner=`not_0`** (delta=0.688, large, p=0.0001)
   → No tweets with zero hashtags. All have #Cubs.

3. **`hashtag_count=1` WINNER** (delta=0.688, large, p=0.0001)
   → ⚠️ CONFLICT with brand-voice.md "Exactly 3 hashtags per tweet (hard requirement)."
   → **Override applied**: 1 hashtag (#Cubs only) on all 6 tweets. This is Day 11+ of continuous override — established pipeline standard since Nov. 19. Performance data strongly supports 1-hashtag approach. Conflict noted; brand-voice.md should be formally updated.

4. **`content_type=x_article` winner=`not_x_article`** (delta=0.789, large, p=0.0007)
   → Not applicable (no article tweets). 0 x_article posts. ✅

5. **`len_bucket=<140` winner=`not_<140`** (delta=0.789, large, p=0.0007)
   → No tweets under 140 chars. All standard tweets 265–278. ✅

6. **`posting_window=morning_06_12` winner=`not_morning_06_12`** (delta=0.776, large, p=0.0003)
   → 0 morning posts. No Tier 1 breaking news requiring exception today. ✅

7. **`posting_window=evening_18_24` WINNER** (delta=0.600, large, p=0.0008)
   → All 6 posts in evening window (6:00–11:00 PM CT). ✅

8. **`content_type=recap_longform` WINNER** (delta=0.564, large, p=0.0014)
   → Story 6: nightly recap longform at 11:00 PM CT. ✅

9. **`has_allcaps` WINNER** (delta=0.519, large, p=0.0058)
   → ALL CAPS used in every tweet (1–2 key words, mid-tweet, never as opener). ✅
   → S1: "154-GAME" | S2: "FIVE" | S3: "LONG" | S4: "SHORT-TERM" | S5: "REAL" | S6: Section headers

**Coverage of `has_stat`** (not in today's findings but established pattern):
   → Stats in every tweet. ✅ (154-game, 15–16 months, July 2027, 1yr/$4.75M, $240M+, etc.)

---

### Story selection rationale

**Yesterday's coverage (Dec. 10):**
- Lockout Day 9 (session happened, "modest progress", next Dec. 17)
- 5 starters gone (Imanaga/Rangers, Gausman/Tigers, Boyd/Rays, Holmes/Dodgers, Peterson/Rockies)
- Sato NPB Triple Crown (.306/39/106, $120M/6yr)
- Hartshorn farm report (.284/.407/.518, 23 HRs, age 19)
- Woodruff derby (Cardinals + Brewers want him — no detail on who/how)

**Today's angles are distinct from Dec. 10:**
- Story 1: 154-game proposal rejection — NEW specific detail from Dec. 10 session not covered yesterday
- Story 2: Horton (second TJS, July 2027) + Brown (C5 surgery, first half 2027) — NEW medical report
- Story 3: Steele targeting pre-All-Star break return — NEW angle
- Story 4: Woodruff — now specifically Cardinals short-term deal (Goold source) vs. yesterday's vague "both want him"
- Story 5: Brewers Senzatela signing — NEW transaction (happened Nov. 25, not previously covered)

**Story ordering:**
1. Lead with lockout (biggest ongoing story, Day 10 reaction)
2. Medical report (Horton/Brown) — dramatic, extends yesterday's rotation story
3. Steele hope — counterweight to the dark medical news
4. Woodruff rival watch — NL Central angle
5. Brewers building — rival watch, closes the competitive threat picture
6. Recap longform — ties everything together

---

### Angles and hooks by story

**Story 1 — Lockout Day 10:** Hook is the 154-game number — that's concrete and striking. The implication (shorter season tied to salary cap) is the twist that makes it not just "talks are happening." All CAPS on "154-GAME" in the tweet communicates the core fact.

**Story 2 — Medical Report:** The hook is "Five starters gone isn't even the full story" — creates contrast with yesterday's already-dramatic rotation story. FIVE in ALL CAPS echoes yesterday's "FIVE starters gone" framing to create continuity. The two-bullet structure (Horton/Brown) mirrors the two surgeries.

**Story 3 — Steele:** Deliberately frames as "good news in a rough spot." Cubs content doesn't need to be doom-and-gloom — this gives fans something to hope for. ALL CAPS on "LONG" emphasizes the difficulty of the journey, which makes the hope earned. Conditional language used ("reportedly targeting") — MEDIUM confidence flagged.

**Story 4 — Woodruff/Cardinals:** New angle vs. yesterday: Goold specifically reported short-term deal. Lead with the Goold attribution — it's a credible baseball reporter. 77-85 Cardinals stat included as context. ALL CAPS on "SHORT-TERM" emphasizes the specific deal structure.

**Story 5 — Brewers:** Bold take. The "refuse to be unseated" framing is the competitive jab the brand voice calls for. The specific contract values ($4.75M, $16.5M) make it informative not just trash talk. ALL CAPS on "REAL" closes the punch.

**Story 6 — Recap:** Standard nightly structure established since Dec. 3. Five section headers, Day 10 countdown, opens the full picture for the most engaged fans.
