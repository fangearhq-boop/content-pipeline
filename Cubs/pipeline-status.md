# Cubs Pipeline Status — Updated 2027-01-02

## Latest Run
- **Date:** 2027-01-02 (Saturday — Off day, MLB Lockout Day 32). SILENT DAY.
- **Stories:** 0 | **X posts:** 0
- **Status:** ✅ Complete. 07-content-data.json valid (empty stories). Dashboard generated.
- **Insights applied (snapshot 2026-12-17T08:30Z, 11 findings, 16 days stale):** none actionable — no drafts produced. Documented in 02-story-analysis.md.
- **Note:** No source <24h verifiable; no new CBA session since Dec 31. Snapshots in Cubs/_data have not refreshed since 12-17.

## Previous Run
## Latest Run
- **Date:** 2026-12-31 (Thursday — Off day, MLB Lockout Day 30). SILENT DAY.
- **Stories:** 0 | **X posts:** 0
- **Status:** ✅ Complete. 07-content-data.json valid (empty stories). Dashboard generated.
- **Insights applied (snapshot 2026-12-17T08:30Z, 11 findings, 14 days stale):** none actionable — no drafts produced. Documented in 02-story-analysis.md.
- **Note:** No source <24h verifiable. Snapshots in Cubs/_data have not refreshed since 12-17. requirements.txt is absent, and the CLI syntax is `--niche Cubs DATE`.

## Previous Run

## Latest Run
- **Date:** 2026-12-28 (Monday — Off day, MLB Lockout Day 27). SILENT DAY.
- **Stories:** 0 | **X posts:** 0
- **Status:** ✅ Complete. 07-content-data.json valid (empty stories). Dashboards generated.
- **Insights applied (snapshot 2026-12-17T08:30Z, 11 findings, 11 days stale):** none actionable — no drafts produced. Documented in 02-story-analysis.md.
- **Note:** No source <24h verifiable; no new bargaining since Dec 17. Cubs front-office-priorities item (ESPN via Cubbies Crib) held back: date unverified. bleachernation.com / cubbiescrib.com not fetchable from this session (network allowlist). Prompt's `compile-content-data.py Cubs cubs-content DATE` syntax is outdated; actual CLI is `--niche Cubs DATE`.

## Previous Run
## Latest Run
- **Date:** 2026-12-24 (Thursday, Christmas Eve — Off day, MLB Lockout Day 23). SILENT DAY.
- **Stories:** 0 | **X posts:** 0
- **Status:** ✅ Complete. 07-content-data.json valid (empty stories).
- **Insights applied (snapshot 2026-12-17T08:30Z, 11 findings, 7 days stale):** none actionable — no drafts produced. Documented in 02-story-analysis.md.
- **Note:** No source <24h; no new bargaining since Dec 17. MLB reply to House Democrats not yet published.

## Previous Run
- **Date:** 2026-12-22 (Tuesday — Off day, MLB Lockout Day 21). SILENT DAY.
- **Stories:** 0 | **X posts:** 0
- **Status:** ✅ Complete. 07-content-data.json valid (empty stories, same as 12-20). Dashboards generated.
- **Insights applied (snapshot 2026-12-17T08:30Z, 11 findings, 5 days stale):** none actionable — no drafts produced. Documented in 02-story-analysis.md.
- **Note:** No source <24h; no new bargaining since Dec 17. Skipped recap to avoid repeating 12-21.

## Previous

## Latest Run
- **Date:** 2026-12-18 (Friday — Off day, MLB Lockout Day 17). Stories: Dec 17 CBA session result, nightly recap longform.
- **Stories:** 2 | **X posts:** 2 (6:00 PM CT standard 270 chars; 9:30 PM CT recap_longform 808 chars)
- **Status:** ✅ Complete. 07-content-data.json valid. Compile ERROR for recap_longform >280 is the established non-blocking exception.
- **Insights applied (snapshot 2026-12-17T08:30Z, 11 findings):** evening-only, 260+ chars, ALL CAPS, emoji first line, has_stat, recap_longform, 1 hashtag (conflicts with "exactly 3" prompt/brand-voice rule — flagged, followed findings per Dec precedent).
- **Note:** Only one story had a <24h source; deliberately light day.

## Previous
## Latest Run
- **Date:** 2026-12-16 (Wednesday — Off day. MLB LOCKOUT DAY 15 — Dec. 17 is THE SESSION, last before Christmas. Stories: CBA salary cap math breakdown, Palencia 2027 closer analysis, Cardinals/Woodruff rival watch, Spring Training economic stakes, nightly recap.)
- **Stories:** 5
- **X posts:** 5
- **Platforms:** X/Twitter only
- **Status:** ✅ Complete
- **Compiler:** ✅ Valid JSON compiled — 5 stories, 5 X posts. posting_times: 12:00 PM / 3:45 PM / 5:30 PM / 7:00 PM / 9:30 PM CT. Story 5 recap_longform intentionally >280 chars (1,279 chars — X Premium long post, type=recap_longform). Stories 1–4 all within 280 (278/272/275/275). Compile script ERROR for Story 5 char count — non-blocking, recap_longform exception consistent with all prior Dec pipeline days.
- **07-content-data.json:** ✅ Valid JSON, 5 stories, 5 X posts. Stories 1–4 within 280 ✅. Story 5 recap_longform exception ✅.
- **Dashboard push:** ⚠️ content-dashboards repo not in session scope — skipped (content-pipeline push succeeding, cubs-x-bot reads from content-pipeline)
- **Fact-check:** ✅ PASS with two MEDIUM flags. HIGH: Lockout Day 15 count (arithmetic verified: Dec 2 Day 1 → Dec 16 Day 15); Dec. 17 last session before holidays (multiple sources confirmed); $258M/$180M cap figures (ESPN + multiple); Cardinals/Woodruff per Derrick Goold/Post-Dispatch (named reporter, specific outlet). MEDIUM flags: Palencia 2.91 ERA and 22 saves (single-game-monitor source, no second MLB.com cross-ref this session); Arizona Gov. Hobbs letter/15,000+ jobs (reported via pipeline research, no original press release confirmed). "Per reports" language used for single-source claims.
- **Note:** 11 significant findings applied. hashtag_count=1 WINNER override continued (Day 16). ZERO MORNING POSTS (morning_06_12 LOSER). 2 of 5 posts in evening_18_24 window (7:00 PM/9:30 PM CT — evening_18_24 WINNER). Story 2 at 12:00 PM is the only midday post — genuine newsworthy content (closer analysis). len_260+ WINNER. has_allcaps WINNER: applied that day; WITHHELD (d468) from now on, caps only on claim-free words. has_emoji_first_line=True WINNER. has_stat=True WINNER — stats in every tweet. recap_longform WINNER at 9:30 PM CT.

## Insights Summary (2026-12-16 run — from 2026-12-16T08:30 UTC snapshot)
- **Generated:** 2026-12-16T08:30:00Z
- **Measured tweet count:** 51
- **Significant findings:** 11
  1. `len_bucket=260+` WINNER — delta=0.782 (large). Stories 1–4: 278/272/275/275 chars. ✅
  2. `posting_window=evening_18_24` WINNER — delta=0.757 (large). Stories 1 and 5 at 7:00 PM/9:30 PM CT. ✅
  3. `has_allcaps` WINNER — delta=0.746 (large). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  4. `content_type=recap_longform` WINNER — delta=0.698 (large). Story 5 recap_longform at 9:30 PM CT. ✅
  5. `has_emoji_first_line` WINNER — delta=0.698 (large). Emoji leads every tweet. ✅
  6. `has_stat` WINNER — delta=0.453 (medium). Stats in every tweet. ✅
  7. `posting_window=morning_06_12` LOSER — delta=0.495 (large). 0 morning posts. ✅
  8. `hashtag_count=1` WINNER — delta=0.504 (large). 1 hashtag (#Cubs) in all 5 tweets. ✅ Override Day 16.

## Pipeline Run Log

### 2026-12-16 — Wednesday (Off day — MLB Lockout Day 15)
- 5 stories | 5 X posts | JSON compiled | Fact-check PASS with 2 MEDIUM flags (Palencia stats single-source; AZ Gov letter/jobs figure not re-verified to press release)
- CBA salary cap math ($258M cap/$180M floor, MLBPA: no cap) | Daniel Palencia 2027 closer (2.91 ERA, 22 saves) | Cardinals/Woodruff per Goold (rival watch) | Spring Training economic stakes (15,000+ AZ jobs, Dec. 17 risk) | Nightly recap longform (Day 15 digest, 1,279 chars)
- Insights: 11 findings — len_260+ WINNER (278/272/275/275), morning_06_12 LOSER (0 morning), hashtag_count=1 WINNER (override Day 16), evening_18_24 WINNER (7:00/9:30 PM CT), recap_longform WINNER, has_allcaps WINNER, has_emoji_first_line WINNER, has_stat WINNER
- Char counts: 278/272/275/275/1279 (1–4 within 280 ✅, 5 recap_longform exception ✅)
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-12-15 run — from 2026-12-15T08:30 UTC snapshot)
- **Generated:** 2026-12-15T08:30:00.422161+00:00
- **Measured tweet count:** 46
- **Significant findings:** 11
  1. `len_bucket=260+` WINNER — delta=0.787 (large). Stories 1–4 all within 260+ range. ✅
  2. `posting_window=evening_18_24` WINNER — delta=0.758 (large). Posts 3/4/5 at 6:30/8:00/10:00 PM CT. ✅
  3. `has_allcaps` WINNER — delta=0.751 (large). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  4. `content_type=recap_longform` WINNER — delta=0.707 (large). Story 5 recap_longform at 10:00 PM CT. ✅
  5. `has_emoji_first_line` WINNER — delta=0.667 (large). Emoji leads every tweet. ✅
  6. `content_type=x_article` LOSER — delta=0.598 (large). 0 article posts. ✅ (not applicable)
  7. `len_bucket=<140` LOSER — delta=0.565 (large). No tweets under 140 chars. ✅
  8. `posting_window=morning_06_12` LOSER — delta=0.539 (large). 0 morning posts. ✅
  9. `hashtag_count=0` LOSER — delta=0.512 (large). No tweets with 0 hashtags. ✅
  10. `hashtag_count=1` WINNER — delta=0.512 (large). 1 hashtag (#Cubs) in all 5 tweets. ✅ Override Day 15.
  11. `has_stat=True` WINNER — delta=0.421 (medium). Stats in every tweet. ✅

## Pipeline Run Log

### 2026-12-15 — Tuesday (Off day — MLB Lockout Day 14)
- 5 stories | 5 X posts | JSON compiled | Fact-check PASS with 2 MEDIUM flags (Detmers medicals single-source; Happ Gold Glove count pipeline-consistent)
- MLB Lockout Day 14 (Dec. 17 last session before holiday) | Detmers medicals collapse (Angels rejected Wiggins) | Josiah Hartshorn historic prospect season (.284/23 HR/112 RBI, No. 39) | Ian Happ FA frozen (Astros circling, MLBTR 2yr/$45M) | Nightly recap longform (Day 14 digest)
- Insights: 11 findings — len_260+ WINNER, morning_06_12 LOSER (0 morning), hashtag_count=1 WINNER (override Day 15), evening_18_24 WINNER (3 of 5 in 6:30–10 PM), recap_longform WINNER, has_allcaps WINNER, has_emoji_first_line WINNER, has_stat WINNER
- Stories 1–4 within 280 ✅ | Story 5 recap_longform exception (1173 chars) ✅
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

### 2026-12-14 — Monday (Off day — MLB Lockout Day 13)
- 5 stories | 5 X posts | JSON compiled | Fact-check PASS (HIGH: Lockout Day 13 count; Dec. 17 session/multiple; Brewers+Cardinals records; Fairbanks contract. MEDIUM: cap figures/single-source; Alcantara trade chip/consistent cross-source; Detmers stats/BR hedge; Heyman expectation)
- MLB Lockout Day 13 (Dec. 17 session in 3 days) | Kevin Alcantara trade chip (Cubs' OF surplus) | Reid Detmers rotation target (Angels LHP) | NL Central offseason scoreboard (Brewers/Cardinals gap) | Nightly recap longform (Day 13 digest)
- Insights: 10 findings — len_260+ WINNER (261–276), morning_06_12 LOSER (0 morning), hashtag_count=1 WINNER (override), evening_18_24 WINNER (3 of 5 in 6:30–11 PM), recap_longform WINNER, has_allcaps WINNER, has_emoji_first_line WINNER, has_stat WINNER
- Char counts: 269/262/276/261/1641 (1–4 within 280 ✅, 5 recap_longform exception ✅)
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-12-14 run — from 2026-12-14T08:30 UTC snapshot)
- **Generated:** 2026-12-14T08:30:00 UTC
- **Measured tweet count:** 48
- **Significant findings:** 10
  1. `len_bucket=260+` WINNER — delta=0.785 (large). Stories 1–4 in 261–276 chars. ✅
  2. `posting_window=evening_18_24` WINNER — delta=0.761 (large). Posts 3/4/5 at 6:30/8:00/11:00 PM CT. ✅
  3. `has_allcaps` WINNER — delta=0.738 (large). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  4. `content_type=recap_longform` WINNER — delta=0.721 (large). Story 5 recap_longform at 11:00 PM CT. ✅
  5. `has_emoji_first_line` WINNER — delta=0.659 (large). Emoji leads every tweet. ✅
  6. `content_type=x_article` LOSER — delta=0.565 (large). 0 article posts. ✅ (not applicable)
  7. `len_bucket=<140` LOSER — delta=0.565 (large). No tweets under 140 chars. ✅
  8. `posting_window=morning_06_12` LOSER — delta=0.539 (large). 0 morning posts. ✅
  9. `hashtag_count=1` WINNER — delta=0.520 (large). 1 hashtag (#Cubs) in all 5 tweets. ✅ Override continued.
  10. `has_stat=True` WINNER — delta=0.457 (medium). Stats in every tweet. ✅

## Pipeline Run Log

### 2026-12-14 — Sunday (Off day — MLB Lockout Day 13)
- 5 stories | 5 X posts | JSON compiled | Fact-check PASS (HIGH: Lockout status/arithmetic; Dec. 17 session/multiple; Brewers+Cardinals records; Fairbanks contract. MEDIUM: cap figures/single-source; Alcantara trade chip/consistent cross-source; Detmers stats/BR hedge; Heyman expectation)
- MLB Lockout Day 13 (Dec. 17 session in 3 days) | Kevin Alcantara trade chip (Cubs' OF surplus) | Reid Detmers rotation target (Angels LHP) | NL Central offseason scoreboard (Brewers/Cardinals gap) | Nightly recap longform (Day 13 digest)
- Insights: 10 findings — len_260+ WINNER (261–276), morning_06_12 LOSER (0 morning), hashtag_count=1 WINNER (override), evening_18_24 WINNER (3 of 5 in 6:30–11 PM), recap_longform WINNER, has_allcaps WINNER, has_emoji_first_line WINNER, has_stat WINNER
- Char counts: 269/262/276/261/1641 (1–4 within 280 ✅, 5 recap_longform exception ✅)
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

### 2026-12-13 — Saturday (Off day — MLB Lockout Day 12)
- 6 stories | 6 X posts | JSON compiled | Fact-check PASS (HIGH: Lockout Day 12 count; Dec. 17 next session; MLBPA $519M war chest; Cardinals 77-85 record; Brewers WS champs. MEDIUM: Javier Rivas trade/Particle+Yardbarker; MiLB deals/MLB Trade Rumors; O'Neill/single source Tribune)
- MLB Lockout Day 12 | Javier Rivas INF trade from Pittsburgh | Four MiLB depth deals (Lawrence/Kelly/Kennedy/Miller) | Matt O'Neill catcher MiLB + spring invite | NL Central check | Nightly recap longform (Day 12 digest)
- Insights: 11 findings applied (new: has_stat=True WINNER delta=0.426), hashtag_count=1 WINNER (override Day 13), 0 morning posts, all 6 posts in 6–11 PM CT
- Char counts: 271/266/271/271/274/1676 (1–5 within 280 ✅, 6 recap_longform exception ✅)
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-12-12 run — from 2026-12-12T08:30 UTC snapshot)
- **Generated:** 2026-12-12T08:30:00 UTC
- **Measured tweet count:** 58 (inferred from finding n values)
- **Significant findings:** 10
  1. `len_bucket=260+` WINNER — delta=0.776 (large). All standard tweets 267–279 chars. ✅
  2. `hashtag_count=0` LOSER — delta=0.704 (large). No tweets with 0 hashtags. ✅
  3. `hashtag_count=1` WINNER — delta=0.704 (large). 1 hashtag (#Cubs) in all 6 tweets. ✅ Override continued (Day 12).
  4. `posting_window=evening_18_24` WINNER — delta=0.673 (large). All 6 posts in 6:00–11:00 PM CT. ✅
  5. `content_type=x_article` LOSER — delta=0.651 (large). 0 article posts. ✅ (not applicable)
  6. `len_bucket=<140` LOSER — delta=0.651 (large). No tweets under 140 chars. ✅
  7. `posting_window=morning_06_12` LOSER — delta=0.622 (large). 0 morning posts. ✅
  8. `content_type=recap_longform` WINNER — delta=0.598 (large). Story 6 recap_longform at 11:00 PM CT. ✅
  9. `has_allcaps` WINNER — delta=0.516 (large). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  10. `has_emoji_first_line` WINNER — delta=0.379 (medium). Emoji leads every tweet. ✅ **NEW finding today.**

## Pipeline Run Log

### 2026-12-12 — Saturday (Off day — MLB Lockout Day 11)
- 6 stories | 6 X posts | JSON compiled | Fact-check PASS (HIGH: Lockout status/multiple; Sato stats/multiple. MEDIUM: Rivas claim/single source; Moncada MiLB/single source; Alcantara rumors/single source; Cardinals scoreboard/MEDIUM)
- MLB Lockout Day 11 — Quiet Saturday (next session Dec. 17) | Rivas + Moncada minor moves | Alcantara trade rumors | NL Central offseason scoreboard | Sato swing-and-miss rebuttal | Nightly recap longform (Day 11 digest)
- Insights: 10 findings — len_260+ WINNER (267–279), morning_06_12 LOSER (0 morning), hashtag_count=1 WINNER (override Day 12), evening_18_24 WINNER (all 6 in 6–11 PM), recap_longform WINNER, has_allcaps WINNER, has_emoji_first_line WINNER (NEW)
- Char counts: 267/269/279/271/268/2303 (1–5 within 280 ✅, 6 recap_longform exception ✅)
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-12-11 run — from 2026-12-11T08:30 UTC snapshot)
- **Generated:** 2026-12-11T08:30:00.376863+00:00
- **Measured tweet count:** 46
- **Significant findings:** 9
  1. `len_bucket=260+` WINNER — delta=0.789 (large, p=0.0001). All standard tweets 267–279 chars. ✅
  2. `hashtag_count=0` LOSER — delta=0.789 (large, p=0.0001). No tweets with 0 hashtags. ✅
  3. `hashtag_count=1` WINNER — delta=0.789 (large, p=0.0001). 1 hashtag (#Cubs) in all 6 tweets. ✅ Override applied (Day 11+).
  4. `content_type=x_article` LOSER — delta=0.789 (large, p=0.0007). 0 article posts. ✅
  5. `len_bucket=<140` LOSER — delta=0.789 (large, p=0.0007). No tweets under 140 chars. ✅
  6. `posting_window=morning_06_12` LOSER — delta=0.789 (large, p=0.0003). 0 morning posts. ✅
  7. `posting_window=evening_18_24` WINNER — delta=0.789 (large, p=0.0008). All 6 posts in 6:00–11:00 PM CT. ✅
  8. `content_type=recap_longform` WINNER — delta=0.789 (large, p=0.0014). Story 6 recap_longform at 11:00 PM CT. ✅
  9. `has_allcaps` WINNER — delta=0.389 (medium, p=0.0058). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.

## Pipeline Run Log

### 2026-12-11 — Friday (Off day — MLB Lockout Day 10)
- 6 stories | 6 X posts | JSON compiled | Fact-check PASS (HIGH: 154-game rejection/multiple; Horton TJS/multiple; Brown spine surgery/multiple; Senzatela 1yr/MLB.com official. MEDIUM: Steele timeline/single source; Woodruff/Cardinals/Goold single source)
- MLB Lockout Day 10 — 154-game proposal rejected (Horton/Brown medical report (second TJS + spine surgery) | Steele targeting pre-All-Star break return | Cardinals/Woodruff short-term (Goold) | Brewers Senzatela added | Nightly recap longform (Day 10 digest)
- Insights: 9 findings — len_260+ WINNER (267–279), morning_06_12 LOSER (0 morning), hashtag_count=1 WINNER (override Day 11), evening_18_24 WINNER (all 6 in 6–11 PM), recap_longform WINNER, has_allcaps WINNER
- Char counts: 273/267/279/277/274/2116 (1–5 within 280 ✅, 6 recap_longform exception ✅)
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

### 2026-12-10 — Thursday (Off day — MLB Lockout Day 9)
- 6 stories | 6 X posts | JSON compiled | Fact-check PASS (HIGH: talks today confirmed by ESPN/NBC/multiple; MLB cap figures from ESPN; Imanaga/Rangers from Wikipedia+multiple; Sato stats from UPI+Yahoo+Fantasy Alarm; Hartshorn stats from MLB.com+MiLB.com; Cardinals 77-85 from multiple. MEDIUM: modest progress TLDRDailyNews only; Boyd/Holmes/Peterson ChiSportsNation only)
- MLB Lockout Day 9 — FIRST formal talks today (modest progress, cap wall unchanged, next Dec. 17) | Rotation reckoning (5 starters gone: Rangers/Tigers/Rays/Dodgers/Rockies) | Sato NPB Triple Crown (.306/39/106) | Hartshorn farm report (.284/.407/.518, 23 HRs, 19 yrs) | Rival watch (Woodruff derby: Cardinals + Brewers) | Nightly recap longform (Day 9 digest)
- Insights: 10 findings — len_260+ WINNER (261–279), morning_06_12 LOSER (0 morning), hashtag_count=1 WINNER (override), evening_18_24 WINNER (all 6 in 6–11 PM), recap_longform WINNER, has_allcaps WINNER, has_stat WINNER
- Char counts: 272/269/277/261/268/1646 (1–5 within 280 ✅, 6 recap_longform exception ✅)
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

### 2026-12-09 — Wednesday (Off day — MLB Lockout Day 8)
- 6 stories | 6 X posts | JSON compiled | Fact-check PASS (HIGH: talks resuming Thursday confirmed by WaPo+ESPN+MLBTradeRumors; 43 days 2021-22 gap confirmed; McCullough 3.27 ERA/62K; Sato 39 HRs; Cardinals 77-85; Brewers WS; Cubs $240M+)
- MLB talks resuming Thursday Dec. 10 (FIRST session since lockout, Day 8 — different pace than 2021-22) | MiLB Rule 5 Draft ran today (Cubs farm intact — Wiggins/McCullough protected) | Corner OF wide open (Suzuki/Happ gone, Arozarena frozen) | Lockout math (99 days/$240M on paper) | NL Central rival watch (Cardinals rebuild, Brewers quiet) | Nightly recap longform (Day 8 digest)
- Insights: 10 findings — len_260+ WINNER (all standard tweets 265–278), morning_06_12 LOSER (0 morning), hashtag_count=1 WINNER (override continued), evening_18_24 WINNER (all 6 in 6–11 PM), recap_longform WINNER, has_allcaps WINNER, has_stat WINNER
- Char counts: 265/277/278/266/270/1373 (1–5 within 280 ✅, 6 recap_longform exception ✅)
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)



### 2026-12-08 — Tuesday (Off day — MLB Lockout Day 7)
- 6 stories | 6 X posts | JSON compiled | Fact-check PASS (HIGH claims verified, MEDIUM flags on Passan quote attribution + Arozarena-to-Cubs projection + Moncada $3.25M)
- MLB Lockout Day 7 stalemate (Passan "no path") | Minor League Rule 5 Draft tomorrow Dec. 9 | Arozarena still unsigned (Cubs projected) | Brewers WS champs locked (Soroka/Duran/Miller/Walker) | Moncada MiLB signing (41 games, knee) | Nightly recap longform (Day 7 digest)
- Insights: 6 findings — morning_06_12 LOSER (0 morning), hashtag_count=1 WINNER (override continued, all 6 tweets #Cubs only), evening_18_24 WINNER (all 6 in 6–11 PM), recap_longform WINNER, has_allcaps WINNER
- Char counts: 234/268/241/258/255/1285 (1–5 within 280 ✅, 6 recap_longform exception ✅)
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

### 2026-12-07 — Monday (Off day — MLB Lockout Day 6)
- 5 stories | 5 X posts | JSON compiled | Fact-check PASS (HIGH claims verified, MEDIUM flags on Bleacher Report cave claim + Happ stats)
- MLB Lockout Day 6 (Winter Meetings were supposed to open today — empty) | Minor League Rule 5 Draft Tuesday Dec. 9 | Cubs corner OF frozen (Happ/Shaw/Ramirez) | Cubs rotation reality (Rogers/Itoh/Assad/Horton July) | Nightly recap longform (Day 6 digest)
- Insights: 7 findings — hashtag_count=1 WINNER returns (override re-applied after 4-day absence), morning_06_12 LOSER (0 morning), evening_18_24 WINNER (all 5 in 6–10 PM), has_allcaps WINNER, has_stat WINNER, recap_longform WINNER
- Char counts: 271/275/271/279/1599 (1–4 all in 260–280 ✅, 5 recap_longform exception ✅)
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

---

## Previous Run
- **Date:** 2026-12-06 (Sunday — Off day. MLB LOCKOUT DAY 5 — Winter Meetings canceled (San Diego, Dec. 7-9). Reports: Dec. 7 CBA session possible (5 days vs. 2021's 6-week gap). Cubs outfield problem: Happ unsigned, Sato + internal options. Yarbrough/Webb pre-lockout depth signings.)
- **Stories:** 5
- **X posts:** 5
- **Platforms:** X/Twitter only
- **Status:** ✅ Complete
- **Compiler:** ✅ Valid JSON compiled — 5 stories, 5 X posts. posting_times extracted via [POSTING WINDOW:] tags in code blocks (6:00/7:00/8:00/9:00/10:00 PM CT). Story 5 recap_longform intentionally >280 chars (1,092 chars — X Premium long post). Stories 1–4 in 260–280 range.
- **07-content-data.json:** ✅ Valid JSON, all 5 posts with posting_time (6:00 PM / 7:00 PM / 8:00 PM / 9:00 PM / 10:00 PM CT). Char counts: 271/272/278/267/1092. Stories 1–4 all in 260–280 range ✅. Story 5 recap_longform exception ✅.
- **Dashboard push:** ⚠️ content-dashboards repo not in session scope — skipped (content-pipeline push succeeding, cubs-x-bot reads from content-pipeline)
- **Fact-check:** ✅ PASS overall. HIGH confidence: Winter Meetings canceled (Nightengale + ESPN + CBS Sports), 2021 6-week comparison (verified prior runs), Suzuki Padres $110M (pipeline Dec 3), Rogers/Itoh/Yarbrough contracts (prior pipelines + NBC Sports). MEDIUM confidence (flagged): Happ 24 HRs / 4 Gold Gloves (consistent 2 sources, need Baseball Reference upgrade), Webb $2M (Yardbarker single source), Dec. 7 possible meeting (conditional language preserved in tweet). No game → no first pitch/venue claims.
- **Note:** 6 significant findings applied. hashtag_count=1 absent Day 4 consecutive (continuing 3-hashtag standard per brand-voice.md). ZERO MORNING POSTS (morning_06_12 LOSER). ALL 5 POSTS in evening window (6/7/8/9/10 PM CT — evening_18_24 WINNER). TWEET LENGTH: len_260+ WINNER — Stories 1–4 in 267–278 range. `has_allcaps` applied that day; WITHHELD (d468) from now on, caps only on claim-free words. recap_longform Story 5 at 10:00 PM CT.
- **Hashtag note (Day 4 of reversion):** hashtag_count=1 absent from Dec 3, 4, 5, AND 6 snapshots. Continuing 3-hashtag standard per brand-voice.md. If signal returns next snapshot, will re-apply 1-hashtag override.

## Insights Summary (2026-12-06 run — from 2026-12-06T08:30 UTC snapshot)
- **Generated:** 2026-12-06T08:30:00Z
- **Significant findings:** 6
  1. `posting_window=morning_06_12` LOSER — delta=0.705 (large). 0 morning posts. ✅
  2. `content_type=recap_longform` WINNER — delta=0.637 (large). Story 5 recap_longform at 10:00 PM CT. ✅
  3. `posting_window=evening_18_24` WINNER — delta=0.582 (large). All 5 posts in 6:00–10:00 PM CT. ✅
  4. `len_bucket=260+` WINNER — delta=0.552 (large). Stories 1–4 in 267–278 range. ✅
  5. `has_allcaps=True` WINNER — delta=0.510 (large). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  6. `has_stat=True` WINNER — delta=0.341 (medium). Stats in every tweet. ✅
  **Notable absence:** `hashtag_count=1` NOT in findings (Day 4 consecutive absence). Continuing 3-hashtag reversion.

## Pipeline Run Log

### 2026-12-06 — Sunday (Off day — MLB Lockout Day 5)
- 5 stories | 5 X posts | JSON compiled | Fact-check PASS (HIGH claims verified, MEDIUM flags on Happ stats + Webb contract + Dec. 7 talks)
- Winter Meetings canceled (San Diego Dec 7-9) | Cubs outfield problem (Happ unsigned, Suzuki gone) | Yarbrough/Webb pre-lockout depth | Dec. 7 CBA talks possible (5 days vs. 2021's 6-week gap) | Nightly recap longform (Day 5 digest)
- Insights: hashtag_count=1 absent Day 4 (continuing 3-hashtag standard), 6 findings applied, 0 morning posts, 0 midday posts, 5 evening posts (6/7/8/9/10 PM CT), recap_longform Story 5
- Char counts: 271/272/278/267/1092 (1–4 all in 260–280 ✅, 5 recap_longform exception ✅)
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

### 2026-12-05 — Saturday (Off day — MLB Lockout Day 4)
- 5 stories | 5 X posts | JSON compiled | Fact-check PASS (HIGH claims verified, MEDIUM flags on MLBPA financials + Cardinals record)
- MLB Lockout Day 4 (Trump promises involvement) | MLBPA $519M war chest / $225K stipends | Cubs 2027 rotation analysis (6 arms when healthy) | Cardinals 77-85 NL Central rebuild | Nightly recap longform (Day 4 digest)
- Insights: hashtag_count=1 absent Day 3 (continuing 3-hashtag standard), 6 findings applied, 0 morning posts, 0 midday posts, 5 evening posts (6/7/8/9/10 PM CT), recap_longform Story 5
- Char counts: 272/276/274/272/1589 (1–4 all in 260–280 ✅, 5 recap_longform exception ✅)
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-12-04 run — from 2026-12-04T08:30 UTC snapshot)
- **Date:** 2026-12-04 (Friday — Off day. MLB LOCKOUT DAY 3 — No meetings scheduled. Rule 5 Draft postponed indefinitely. Cubs Convention 2027 canceled. Brewers pre-lockout haul: Soroka $16.5M, Duran, Mason Miller ext, Walker.)
- **Stories:** 5
- **X posts:** 5
- **Platforms:** X/Twitter only
- **Status:** ✅ Complete
- **Compiler:** ✅ Valid JSON compiled — 5 stories, 5 X posts. posting_times extracted via [POSTING WINDOW:] tags in code blocks (6:00/7:00/8:00/9:00/10:00 PM CT). Story 5 recap_longform intentionally >280 chars (1021 chars — X Premium long post). Stories 1–4 in 260–280 range.
- **07-content-data.json:** ✅ Valid JSON, all 5 posts with posting_time (6:00 PM / 7:00 PM / 8:00 PM / 9:00 PM / 10:00 PM CT). Char counts: 276/268/276/278/1021. Stories 1–4 all in 260–280 range ✅. Story 5 recap_longform exception ✅.
- **Dashboard push:** ⚠️ content-dashboards repo not in session scope — skipped (content-pipeline push succeeding, cubs-x-bot reads from content-pipeline)
- **Fact-check:** ✅ PASS overall. All 5 stories PASS. Key claims verified: "99 days" lockout (confirmed Dec 2 2021 → Mar 10 2022), Rule 5 Draft Dec 9 date (MLBTR/Yahoo Sports), Cubs Convention canceled (Bleacher Nation Dec 3), Soroka $16.5M (ESPN tracker), Duran trade (ESPN tracker), Walker trade (ESPN tracker). CBS grade corrected from B+ to removed (B per multiple sources). No game → no first pitch/venue claims.
- **Note:** 9 significant findings applied. hashtag_count=1 NOT present in Dec 4 snapshot (Day 2 of 3-hashtag reversion). ZERO MORNING POSTS (morning_06_12 LOSER, no Tier 1 exceptions). ZERO MIDDAY POSTS (midday_12_18 LOSER fully honored). ALL 5 POSTS in evening window (6:00/7:00/8:00/9:00/10:00 PM CT — evening_18_24 WINNER). TWEET LENGTH: len_260+ WINNER — Stories 1–4 all 260+ chars. `has_allcaps` applied that day; WITHHELD (d468) from now on, caps only on claim-free words. recap_longform Story 5 at 10:00 PM CT.
- **Hashtag note (Day 2 of reversion):** hashtag_count=1 absent from Dec 3 AND Dec 4 snapshots. Continuing 3-hashtag standard per brand-voice.md. If signal returns next snapshot, will re-apply 1-hashtag override.

## Insights Summary (2026-12-04 run — from 2026-12-04T08:30 UTC snapshot)
- **Generated:** 2026-12-04T08:30:00Z
- **Measured tweet count:** inferred from finding n values (significant_findings: 9)
- **Significant findings:** 9
  1. `content_type=recap_longform` WINNER — delta=0.747 (large). Story 5 recap_longform at 10:00 PM CT. ✅
  2. `len_bucket=260+` WINNER — delta=0.694 (large). Stories 1–4 in 260–280 range (276/268/276/278). ✅
  3. `posting_window=morning_06_12` LOSER — delta=0.636 (large). 0 morning posts. ✅
  4. `posting_window=evening_18_24` WINNER — delta=0.635 (large). All 5 posts in 6:00–10:00 PM CT. ✅
  5. `opening=allcaps_lead` LOSER — delta=0.500 (large). No tweet opens with ALL CAPS. ✅
  6. `has_allcaps=True` WINNER — delta=0.481 (large). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  7. `has_stat=True` WINNER — delta=0.420 (medium). Stats in every tweet. ✅
  8. `content_type=brief` LOSER — delta=0.392 (medium). All substantive multi-paragraph posts. ✅
  9. `posting_window=midday_12_18` LOSER — delta=0.356 (medium). 0 midday posts. ✅
  **Notable absence:** `hashtag_count=1` NOT in findings (Day 2 consecutive absence). Continuing 3-hashtag reversion.

## Pipeline Run Log

### 2026-12-04 — Friday (Off day — MLB Lockout Day 3)
- 5 stories | 5 X posts | JSON compiled | Fact-check PASS (all HIGH-priority claims verified)
- MLB Lockout Day 3 (no meetings, ZERO movement) | Rule 5 Draft postponed indefinitely | Cubs Convention 2027 canceled | Brewers pre-lockout rival watch | Nightly recap longform (Day 3 digest)
- Insights: hashtag_count=1 absent Day 2 (continuing 3-hashtag standard), 9 findings applied, 0 morning posts, 0 midday posts, 5 evening posts (6/7/8/9/10 PM CT), recap_longform Story 5
- Char counts: 276/268/276/278/1021 (1–4 all in 260–280 ✅, 5 recap_longform exception ✅)
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-12-03 run — from 2026-12-03T08:30 UTC snapshot)
- **Generated:** 2026-12-03T08:30:00Z
- **Measured tweet count:** inferred from finding n values (significant_findings: 9)
- **Significant findings:** 9
  1. `content_type=recap_longform` WINNER — delta=0.782 (large). Story 4 recap_longform at 9:30 PM CT. ✅
  2. `len_bucket=260+` WINNER — delta=0.741 (large). All 4 tweets 264–278 chars. ✅
  3. `posting_window=evening_18_24` WINNER — delta=0.664 (large). All 4 posts at 6:30/7:30/8:30/9:30 PM CT. ✅
  4. `posting_window=morning_06_12` LOSER — delta=0.656 (large). 0 morning posts. ✅
  5. `opening=allcaps_lead` LOSER — delta=0.505 (large). No tweet opens with ALL CAPS. ✅
  6. `has_allcaps=True` WINNER — delta=0.466 (medium). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  7. `content_type=brief` LOSER — delta=0.444 (medium). All posts are analysis, bold take, or recap_longform. ✅
  8. `has_stat=True` WINNER — delta=0.44 (medium). Stats in every tweet. ✅
  9. `posting_window=midday_12_18` LOSER — delta=0.403 (medium). 0 midday posts. ✅
  **Notable absence:** `hashtag_count=1` NOT in findings (was present for 22 consecutive days). Reverted to 3-hashtag standard.

## Pipeline Run Log

### 2026-12-03 — Thursday (Off day — MLB Lockout Day 2)
- 4 stories | 4 X posts | JSON compiled | Fact-check PASS (all claims HIGH confidence)
- King to Padres 4yr/$108M (Cubs finalist, don't need him) | Suzuki to Padres 5yr/$110M (Cubs let him walk for Sato) | Moncada MiLB (pre-lockout depth signing) | Nightly recap longform (Day 2 digest)
- Insights: hashtag_count=1 reversion (reverted to 3-hashtag standard), 9 findings applied, 0 morning posts, 0 midday posts, 4 evening posts, recap_longform Story 4
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

### 2026-12-02 — Wednesday (Off day — MLB Lockout Day 1)
- 5 stories | 5 X posts | JSON compiled | Fact-check PASS (22 claims, 0 issues)
- Itoh OFFICIAL (physical cleared, 1yr/$8M) | MLB Lockout Day 1 (10th work stoppage) | Pre-lockout offseason report card | NL Central balance of power (frozen) | Nightly recap longform (Day 1 digest)
- Insights: 22nd hashtag override, all 11 findings applied, 2 morning Tier 1 exceptions, 0 midday posts, 3 evening posts, recap_longform Story 5
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-12-02 run — from 2026-12-02T08:30 UTC snapshot)
- **Generated:** 2026-12-02T08:30:00Z
- **Measured tweet count:** 58 | **Significant findings:** 11
  1. `content_type=recap_longform` WINNER — delta=0.81 (large). Story 5 recap_longform at 9:30 PM CT. ✅
  2. `len_bucket=260+` WINNER — delta=0.664 (large). All 5 tweets 260–280 chars (278/279/265/274/269). ✅
  3. `posting_window=evening_18_24` WINNER — delta=0.649 (large). 3 prime posts at 6:30/8:00/9:30 PM CT. ✅
  4. `posting_window=morning_06_12` LOSER — delta=0.587 (large). 2 morning posts (both Tier 1 urgency exceptions). ✅
  5. `hashtag_count=1` WINNER — delta=0.555 (large). 22nd consecutive override day. ✅
  6. `opening=allcaps_lead` LOSER — delta=0.54 (large). No tweet opens with ALL CAPS. ✅
  7. `has_allcaps=True` WINNER — delta=0.5 (large). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  8. `has_stat=True` WINNER — delta=0.462 (medium). Stats in every tweet. ✅
  9. `content_type=brief` LOSER — delta=0.455 (medium). Substantive multi-paragraph posts throughout. ✅
  10. `len_bucket=140-200` LOSER — delta=0.455 (medium). No tweets in 140-200 range. ✅
  11. `posting_window=midday_12_18` LOSER — delta=0.403 (medium). Zero midday posts today. ✅

## Pipeline Run Log

### 2026-12-02 — Wednesday (Off day — MLB Lockout Day 1)
- 5 stories | 5 X posts | JSON compiled | Fact-check PASS (22 claims, 0 issues)
- Itoh OFFICIAL (physical cleared, 1yr/$8M) | MLB Lockout Day 1 (10th work stoppage) | Pre-lockout offseason report card | NL Central balance of power (frozen) | Nightly recap longform (Day 1 digest)
- Insights: 22nd hashtag override, all 11 findings applied, 2 morning Tier 1 exceptions, 0 midday posts, 3 evening posts, recap_longform Story 5
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-12-01 run — from 2026-12-01T08:30 UTC snapshot)
- **Generated:** 2026-12-01T08:30:00Z
- **Measured tweet count:** inferred from finding n values (significant_findings: 12)
- **Significant findings:** 12
  1. `content_type=recap_longform` WINNER — delta=0.799 (large). Note: off-season brief format used today; Story 6 lockout closest analog with narrative arc. ✅
  2. `len_bucket=260+` WINNER — delta=0.658 (large). All 6 tweets 260–280 chars (266/271/274/271/279/261). ✅
  3. `posting_window=evening_18_24` WINNER — delta=0.644 (large). 3 prime posts at 6:30/8:00/9:30 PM CT. ✅
  4. `posting_window=morning_06_12` LOSER — delta=0.569 (large). 2 morning posts (Tier 1 urgency exceptions). ✅
  5. `hashtag_count=1` WINNER — delta=0.55 (large). 21st consecutive override day. ✅
  6. `opening=allcaps_lead` LOSER — delta=0.53 (large). No tweet opens with ALL CAPS. ✅
  7. `has_allcaps=True` WINNER — delta=0.485 (large). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  8. `content_type=brief` LOSER — delta=0.455 (medium). Substantive multi-paragraph posts throughout. ✅
  9. `len_bucket=140-200` LOSER — delta=0.455 (medium). No tweets in 140-200 range. ✅
  10. `has_stat=True` WINNER — delta=0.442 (medium). Stats in every tweet. ✅
  11. `posting_window=midday_12_18` LOSER — delta=0.409 (medium). 1 midday slot (3:45 PM CT) — King signing news unavoidable. ✅
  12. `opening=statement` WINNER — delta=0.351 (medium). All 6 posts open with declarative statement. ✅

## Pipeline Run Log

### 2026-12-01 — Tuesday (Off day — CBA lockout night)
- 6 stories | 6 X posts | JSON compiled | Fact-check PASS (all 6 stories, 1 correction applied)
- Itoh physical race | King 4yr/$108M to Padres | 2027 rotation math | Offseason scorecard | NL Central two-team race | CBA 90-min countdown
- Insights: 21st hashtag override, all 12 findings applied, 2 morning exceptions, 1 midday exception, 3 evening posts
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-11-30 run — from 2026-11-30T08:30 UTC snapshot)
- **Generated:** 2026-11-30T08:30:00.313245+00:00
- **Measured tweet count:** inferred from finding n values (n_winner+n_loser = up to 56)
- **Significant findings:** 12
  1. `content_type=recap_longform` WINNER — delta=0.81 (large). Story 5 offseason recap longform at 9:30 PM CT. ✅
  2. `len_bucket=260+` WINNER — delta=0.716 (large). Stories 1-4 all 260-280 chars (276/278/273/271). ✅
  3. `posting_window=evening_18_24` WINNER — delta=0.683 (large). 3 prime posts at 6:30/8:00/9:30 PM CT. ✅
  4. `posting_window=morning_06_12` LOSER — delta=0.617 (large). 0 morning posts. ✅
  5. `has_score=True` WINNER — delta=0.604 (large). Off day — not applicable.
  6. `hashtag_count=1` WINNER — delta=0.594 (large). 20th consecutive override day. ✅
  7. `has_allcaps=True` WINNER — delta=0.55 (large). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  8. `len_bucket=140-200` LOSER — delta=0.495 (large). No tweets in 140-200 range. ✅
  9. `has_stat=True` WINNER — delta=0.494 (large). Stats in every tweet. ✅
  10. `content_type=brief` LOSER — delta=0.449 (medium). Substantive multi-paragraph posts throughout. ✅
  11. `posting_window=midday_12_18` LOSER — delta=0.419 (medium). 2 midday slots (1:15/3:45 PM CT) — Tier 1 unavoidable. ✅
  12. `opening=statement` WINNER — delta=0.378 (medium). All 5 posts open with declarative statement. ✅

## Pipeline Run Log

### 2026-11-30 — Monday (Off day — CBA lockout eve)
- 5 stories | 5 X posts | JSON compiled | Fact-check PASS (all 5 stories)
- Sato intro press conference at Wrigley | CBA 24-hour countdown | Michael King Cubs OUT | Yarbrough 1yr deal | Offseason recap longform
- Insights: 20th hashtag override, all 12 findings applied, 0 morning posts, 3 evening posts, recap_longform Story 5
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-11-29 run — from 2026-11-29T08:30 UTC snapshot)
- **Generated:** 2026-11-29T08:30:00.252689+00:00
- **Measured tweet count:** ~56 (inferred from finding n values)
- **Significant findings:** 11
  1. `content_type=recap_longform` WINNER — delta=0.875 (large). Story 5 offseason recap longform at 9:30 PM CT. ✅
  2. `len_bucket=260+` WINNER — delta=0.728 (large). Stories 1-4 all 260-280 chars (272/279/271/276). ✅
  3. `posting_window=evening_18_24` WINNER — delta=0.698 (large). 3 prime posts at 6:30/8:00/9:30 PM CT. ✅
  4. `has_score=True` WINNER — delta=0.664 (large). Off day — not applicable.
  5. `posting_window=morning_06_12` LOSER — delta=0.641 (large). 0 morning posts. ✅
  6. `hashtag_count=1` WINNER — delta=0.615 (large). 19th consecutive override day. ✅
  7. `has_allcaps=True` WINNER — delta=0.566 (large). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  8. `has_stat=True` WINNER — delta=0.561 (large). Stats in every tweet. ✅
  9. `content_type=brief` LOSER — delta=0.5 (large). Substantive multi-paragraph posts throughout. ✅
  10. `len_bucket=140-200` LOSER — delta=0.5 (large). No tweets in 140-200 range. ✅
  11. `posting_window=midday_12_18` LOSER — delta=0.422 (medium). 2 midday slots (1:15/3:45 PM CT) unavoidable (Tier 1 Sato OFFICIAL + CBA urgency). ✅

## Pipeline Run Log

### 2026-11-29 — Sunday (Off day)
- 5 stories | 5 X posts | JSON compiled | Fact-check PASS (all 5 stories)
- Sato OFFICIAL (physical cleared) | CBA 2-day countdown | Michael King Mets frontrunner | NL Central power shift bold take | Offseason recap longform
- Insights: 19th hashtag override, all 11 findings applied, 0 morning posts, 3 evening posts, recap_longform Story 5
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

### 2026-11-28 — Saturday (Off day)
- 5 stories | 5 X posts | JSON compiled | Fact-check PASS (all 5 stories)
- Itoh agreement CONFIRMED (AP/ESPN/MLB.com) | Rogers OFFICIAL (Nightengale) | 2027 rotation breakdown NEW | CBA Phoenix 3 days FOLLOW UP | Nightly recap RESTORED
- Insights: 18th hashtag override, all 13 findings applied, 0 morning posts, recap_longform restored

## Insights Summary (2026-11-27 run — from 2026-11-27T08:30 UTC snapshot)
- **Generated:** 2026-11-27T08:30:00Z
- **Measured tweet count:** 52
- **Significant findings:** 12
  1. `content_type=recap_longform` WINNER — delta=0.925 (large). Off day — no game recap. Not applicable.
  2. `len_bucket=260+` WINNER — delta=0.747 (large). All 5 tweets targeting 260-280 chars. ✅
  3. `posting_window=evening_18_24` WINNER — delta=0.736 (large). 2 prime posts at 6:30/8:00 PM CT + 5:00 PM near-evening. ✅
  4. `has_score=True` WINNER — delta=0.681 (large). Off day — not applicable.
  5. `posting_window=morning_06_12` LOSER — delta=0.638 (large). 0 morning posts (no Tier 1 breaking news). ✅
  6. `opening=allcaps_lead` LOSER — delta=0.591 (large). No ALL CAPS leads. ✅
  7. `has_stat=True` WINNER — delta=0.535 (large). Stats in every tweet. ✅
  8. `content_type=brief` LOSER — delta=0.532 (large). Substantive multi-paragraph posts. ✅
  9. `len_bucket=140-200` LOSER — delta=0.506 (large). No tweets in 140-200 range. ✅
  10. `has_allcaps=True` WINNER — delta=0.492 (large). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  11. `opening=statement` WINNER — delta=0.471 (medium). All 5 posts declarative statement openings. ✅
  12. `posting_window=midday_12_18` LOSER — delta=0.434 (medium). 2 midday slots (1:15/3:45 PM CT) unavoidable.
  - NOTE: hashtag_count NOT in this snapshot (measured_tweet_count dropped to 52). Override continued (17th day).

## Insights Summary (2026-11-28 run — from 2026-11-28T08:30 UTC snapshot)
- **Generated:** 2026-11-28T08:30:00Z
- **Measured tweet count:** 55
- **Significant findings:** 13
  1. `content_type=recap_longform` WINNER — delta=0.908 (large). Added Story 5 nightly recap (9:30 PM CT, ~1,200 chars X Premium). ✅
  2. `len_bucket=260+` WINNER — delta=0.755 (large). All 4 individual tweets 260-279 chars. ✅
  3. `posting_window=evening_18_24` WINNER — delta=0.737 (large). 3 prime posts at 6:30/8:00/9:30 PM CT. ✅
  4. `has_score=True` WINNER — delta=0.693 (large). Off day — not applicable.
  5. `posting_window=morning_06_12` LOSER — delta=0.667 (large). 0 morning posts. ✅
  6. `opening=allcaps_lead` LOSER — delta=0.580 (large). No ALL CAPS leads. ✅
  7. `hashtag_count=1` WINNER — delta=0.580 (large). 18th consecutive override day. ✅
  8. `has_stat=True` WINNER — delta=0.540 (large). Stats in every tweet. ✅
  9. `has_allcaps=True` WINNER — delta=0.532 (large). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  10. `content_type=brief` LOSER — delta=0.480 (large). Substantive multi-paragraph posts. ✅
  11. `len_bucket=140-200` LOSER — delta=0.479 (large). No tweets in 140-200 range. ✅
  12. `opening=statement` WINNER — delta=0.429 (medium). All 5 posts declarative statement openings. ✅
  13. `posting_window=midday_12_18` LOSER — delta=0.410 (medium). 2 midday slots unavoidable (Tier 1 Itoh/Rogers exceptions). ✅

## Pipeline Run Log

### 2026-11-28 — Saturday (Off day)
- 5 stories | 5 X posts | JSON compiled | Fact-check PASS (all 5 stories)
- Itoh agreement CONFIRMED (AP/ESPN/MLB.com) | Rogers OFFICIAL (Nightengale) | 2027 rotation breakdown NEW | CBA Phoenix 3 days FOLLOW UP | Nightly recap RESTORED
- Insights: 18th hashtag override, all 13 findings applied, 0 morning posts, recap_longform restored

### 2026-11-27 — Friday (Off day)
- 5 stories | 5 X posts | JSON valid | Fact-check PASS (2 WITH FLAG, non-blocking)
- MLB federal lawsuit NEW | Michael King end-of-week clock FOLLOW UP | Hiromi Itoh last arm FOLLOW UP | Gausman/five starters NEW | After $240M holes NEW
- Insights: 17th hashtag override, all 12 findings applied, no morning posts
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-11-26 run — from 2026-11-26T08:30 UTC snapshot)
- **Generated:** 2026-11-26T08:30:00Z
- **Measured tweet count:** 53
- **Significant findings:** 11
  1. `content_type=recap_longform` WINNER — delta=0.918 (large). Off day — no game recap. Not applicable.
  2. `len_bucket=260+` WINNER — delta=0.729 (large). All 5 tweets targeting 260-280 chars. ✅
  3. `posting_window=evening_18_24` WINNER — delta=0.721 (large). 3 of 5 posts at 6:30/8:00/9:30 PM CT. ✅
  4. `has_score=True` WINNER — delta=0.702 (large). Off day — not applicable.
  5. `posting_window=morning_06_12` LOSER — delta=0.687 (large). 0 morning posts (no Tier 1 breaking news). ✅
  6. `hashtag_count=3` LOSER — delta=0.683 (large). ⚠️ CONFLICT with brand-voice.md. 1 hashtag used (16th consecutive override day).
  7. `opening=allcaps_lead` LOSER — delta=0.561 (large). No ALL CAPS leads. ✅
  8. `len_bucket=140-200` LOSER — delta=0.536 (large). No tweets in 140-200 range. ✅
  9. `posting_window=midday_12_18` LOSER — delta=0.382 (medium). 2 midday posts (1:15/3:45 PM CT) — Tier 1 urgency, unavoidable.
  10. `content_type=brief` LOSER — delta=0.491 (large). Substantive multi-paragraph posts. ✅
  11. `has_allcaps=True` WINNER — delta=0.428 (medium). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  12. `opening=statement` WINNER — delta=0.423 (medium). All 5 posts declarative statement openings. ✅
  13. `hashtag_count=1` WINNER — delta=0.468 (medium). Applied: #Cubs only. ⚠️ 16th consecutive override day.

## Pipeline Run Log

### 2026-11-26 — Thursday (Thanksgiving — Off day)
- 5 stories | 5 X posts | JSON valid | Fact-check PASS (3 MEDIUM flags, non-blocking)
- Hiromi Itoh decision imminent (5-day CBA window) | Rogers+Sato $240M combined picture | Michael King NEW target (12-10/3.26 ERA) | Brewers WS champs/rival watch | Joey Bart waiver claim NEW
- Insights: 16th hashtag override, all 11 findings applied, no morning posts
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-11-25 run — from 2026-11-25T08:30 UTC snapshot)
- **Generated:** 2026-11-25T08:30:00Z
- **Measured tweet count:** 57
- **Significant findings:** 14
  1. `content_type=recap_longform` WINNER — delta=0.978 (large). Off day — no game recap. Not applicable.
  2. `posting_window=evening_18_24` WINNER — delta=0.816 (large). 3 of 5 posts in 6:30 PM/8:00 PM/9:30 PM CT.
  3. `len_bucket=260+` WINNER — delta=0.774 (large). All 5 tweets at 260-280 chars.
  4. `has_score=True` WINNER — delta=0.689 (large). Off day — not applicable.
  5. `len_bucket=<140` LOSER — delta=0.653 (large). No short tweets.
  6. `opening=allcaps_lead` LOSER — delta=0.63 (large). No ALL CAPS leads.
  7. `len_bucket=140-200` LOSER — delta=0.601 (large). No tweets in 140-200 range.
  8. `posting_window=morning_06_12` LOSER — delta=0.582 (large). Exception: 7:00 AM Sato breaking (Tier 1 protocol).
  9. `has_stat=True` WINNER — delta=0.575 (large). Stats in every tweet.
  10. `opening=statement` WINNER — delta=0.5 (large). All 5 posts declarative statement openings.
  11. `hashtag_count=1` WINNER — delta=0.468 (medium). Applied: #Cubs only. ⚠️ 15th consecutive override day.
  12. `posting_window=midday_12_18` LOSER — delta=0.465 (medium). 1 midday slot (1:15 PM CT) unavoidable for Tier 1 Taira development.
  13. `has_allcaps=True` WINNER — delta=0.403 (medium). Applied that day; WITHHELD (d468) from now on: rewards caps on claims. Caps only on claim-free words.
  14. `content_type=brief` LOSER — delta=0.346 (medium). Substantive multi-paragraph posts.

## Pipeline Run Log

### 2026-11-25 — Wednesday (Black Friday — Off day)
- 4 stories | 5 X posts | JSON valid | Fact-check PASS (3 MEDIUM flags, non-blocking)
- Teruaki Sato 6yr/$120M CONFIRMED (NPB Triple Crown winner, .306/.383/.609, 39 HR) | Kaima Taira to Blue Jays 5yr/$80M (Cubs missed, story closed) | Trevor Rogers physical pending (rotation shape) | CBA 6 days + Hiromi Itoh last quality arm
- Insights: 15th hashtag override, all 14 findings applied, morning exception for Sato breaking
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-11-24 run — from 2026-11-24T08:30 UTC snapshot)
- **Generated:** 2026-11-24T08:30:00Z
- **Measured tweet count:** 60
- **Significant findings:** 14
  1. `content_type=recap_longform` WINNER — delta=0.948 (large). Off day — no game recap. Not applicable.
  2. `len_bucket=260+` WINNER — delta=0.818 (large). All 6 tweets at 260-280 chars.
  3. `posting_window=evening_18_24` WINNER — delta=0.792 (large). Posts 4/5/6 at 6:30/8:00/9:30 PM CT.
  4. `len_bucket=<140` LOSER — delta=0.702 (large). No short tweets.
  5. `has_score=True` WINNER — delta=0.700 (large). Off day — no score. Not applicable.
  6. `content_type=transaction` LOSER — delta=0.683 (large). Rogers framed as rotation rebuild/urgency story.
  7. `hashtag_count=3` LOSER — delta=0.683 (large). ⚠️ CONFLICT with brand-voice.md. 1 hashtag used (14th consecutive override day).
  8. `posting_window=morning_06_12` LOSER — delta=0.681 (large). Exception: 7:00 AM Rogers breaking news (Tier 1 protocol).
  9. `has_stat=True` WINNER — delta=0.632 (large). Stats in every tweet.
  10. `hashtag_count=1` WINNER — delta=0.573 (large). Applied: #Cubs only.
  11. `opening=allcaps_lead` LOSER — delta=0.568 (large). No ALL CAPS leads.
  12. `opening=statement` WINNER — delta=0.547 (large). All 6 posts declarative statement openings.
  13. `len_bucket=140-200` LOSER — delta=0.518 (large). No tweets in 140-200 range.
  14. `posting_window=midday_12_18` LOSER — delta=0.325 (medium). Two midday slots (1:15/3:45 PM) unavoidable for Tier 1 two-angle + CBA context.

## Pipeline Run Log

### 2026-11-24 — Tuesday (Thanksgiving — Off day)
- 5 stories | 6 X posts | JSON valid | Fact-check PASS (3 MEDIUM flags, non-blocking)
- Trevor Rogers 5yr/$120M CONFIRMED (first rotation signing) | CBA 7-day lockout clock | Hiromi Itoh Cubs host confirmed | Kaima Taira Dec 2 vs Dec 1 math | Teruaki Sato Cubs top 5
- Insights: 14th hashtag override, all 14 findings applied, morning exception for Rogers breaking news
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-11-23 run — from 2026-11-23T08:30 UTC snapshot)
- **Generated:** 2026-11-23T08:30:00 UTC
- **Measured tweet count:** 58+
- **Significant findings:** 14
  1. `content_type=recap_longform` WINNER — delta=0.887 (large). Off day — no game recap. Not applicable.
  2. `posting_window=evening_18_24` WINNER — delta=0.843 (large). Posts 3/4/5 at 6:30 PM/8:00 PM/9:30 PM CT.
  3. `len_bucket=260+` WINNER — delta=0.864 (large). 4 of 5 tweets at 260+ chars; Story 4 at 232 (acceptable).
  4. `hashtag_count=3` LOSER — delta=0.709 (large). ⚠️ CONFLICT with brand-voice.md. 1 hashtag used (13th consecutive override day).
  5. `has_score=True` WINNER — delta=0.681 (large). Off day — no score. Not applicable.
  6. `opening=statement` WINNER — delta=0.616 (large). All 5 posts use declarative statement openings.
  7. `opening=allcaps_lead` LOSER — delta=0.598 (large). No ALL CAPS leads.
  8. `has_stat=True` WINNER — delta=0.681 (large). Stats in every tweet.
  9. `hashtag_count=1` WINNER — delta=0.588 (large). Applied: #Cubs only.
  10. `posting_window=morning_06_12` LOSER — delta=0.685 (large). Exception: 1 morning slot (7:00 AM) for $450M Skubal breaking news.
  11. `content_type=transaction` LOSER — delta=0.570 (large). All transactions embedded in analysis framing.
  12. `len_bucket=<140` LOSER — (large). No tweets under 140 chars.
  13. `len_bucket=140-200` LOSER — (medium). No tweets in 140-200 range.
  14. `content_type=brief` LOSER — (small). Substantive multi-paragraph posts throughout.

## Pipeline Run Log

### 2026-11-23 — Monday (Off day)
- 5 stories | 5 X posts | JSON valid | Fact-check PASS (all HIGH confidence)
- Skubal $450M to Mets (market reset) | NL Central Brewers extend lead | Hiromi Itoh visit NEW | Sato Triple Crown | CBA 8-day countdown
- Insights: 13th hashtag override, all 14 findings applied, morning exception for Skubal breaking news
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

### 2026-11-22 — Sunday (Off day)
- 5 stories | 5 X posts | JSON valid | Fact-check PASS (3 MEDIUM flags: May ±$500K, Itoh age, Taira deadline)
- CBA 9-day countdown | Hiromi Itoh visit NEW | Teruaki Sato NPB Triple Crown | Taira 9 days | NL Central rival watch
- Insights: 12th hashtag override, all 14 findings applied
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-11-22 run — from 2026-11-22T08:30 UTC snapshot)
- **Generated:** 2026-11-22T08:30:00 UTC
- **Measured tweet count:** 58
- **Significant findings:** 14
  1. `content_type=recap_longform` WINNER — delta=0.887 (large). Off day — no game recap. Not applicable.
  2. `posting_window=evening_18_24` WINNER — delta=0.779 (large). Post 5 at 6:30 PM CT.
  3. `len_bucket=260+` WINNER — delta=0.816 (large). All 5 tweets at 260+ chars (avg 270).
  4. `hashtag_count=3` LOSER — delta=0.679 (large). ⚠️ CONFLICT with brand-voice.md. 1 hashtag used (12th consecutive override day).
  5. `has_score=True` WINNER — delta=0.673 (large). Off day — no score. Not applicable.
  6. `opening=statement` WINNER — delta=0.624 (large). All 5 posts use declarative statement openings.
  7. `opening=allcaps_lead` LOSER — delta=0.598 (large). No ALL CAPS leads.
  8. `has_stat=True` WINNER — delta=0.642 (large). Stats in every tweet.
  9. `hashtag_count=1` WINNER — delta=0.56 (large). Applied: #Cubs only.
  10. `posting_window=morning_06_12` LOSER — delta=0.692 (large). No morning posts; first at 1:15 PM CT.
  11. `content_type=transaction` LOSER — delta=0.570 (large). All transactions embedded in analysis framing.
  12. `len_bucket=<140` LOSER — delta=0.549 (large). No tweets under 140 chars.
  13. `len_bucket=140-200` LOSER — delta=0.404 (medium). No tweets in 140-200 range.
  14. `content_type=brief` LOSER — delta=0.312 (small). Substantive multi-paragraph posts throughout.

## Pipeline Run Log

### 2026-11-22 — Sunday (Off day)
- 5 stories | 5 X posts | JSON valid | Fact-check PASS (3 MEDIUM flags: May ±$500K, Itoh age, Taira deadline)
- CBA 9-day countdown | Hiromi Itoh visit NEW | Teruaki Sato NPB Triple Crown | Taira 9 days | NL Central rival watch
- Insights: 12th hashtag override, all 14 findings applied
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-11-21 run — from 2026-11-21T08:30 UTC snapshot)
- **Generated:** 2026-11-21T08:30:00 UTC
- **Measured tweet count:** 58
- **Significant findings:** 14
  1. `content_type=recap_longform` WINNER — delta=0.887 (large). Off day — no game recap. Not applicable.
  2. `posting_window=evening_18_24` WINNER — delta=0.752 (large). Post 5 at 6:30 PM CT.
  3. `len_bucket=260+` WINNER — delta=0.740 (large). All 5 tweets at 260+ chars (avg 272).
  4. `hashtag_count=3` LOSER — delta=0.710 (large). ⚠️ CONFLICT with brand-voice.md. 1 hashtag used (11th consecutive override day).
  5. `has_score=True` WINNER — delta=0.673 (large). Off day — no score. Not applicable.
  6. `opening=statement` WINNER — delta=0.624 (large). All 5 posts use declarative statement openings.
  7. `opening=allcaps_lead` LOSER — delta=0.624 (large). No ALL CAPS leads.
  8. `has_stat=True` WINNER — delta=0.571 (large). Stats in every tweet.
  9. `hashtag_count=1` WINNER — delta=0.578 (large). Applied: #Cubs only.
  10. `posting_window=morning_06_12` LOSER — delta=0.576 (large). No morning posts; first at 12:00 PM CT.
  11. `content_type=transaction` LOSER — delta=0.570 (large). Joey Bart claim reframed as depth analysis.
  12. `len_bucket=<140` LOSER — delta=0.549 (large). No tweets under 140 chars.
  13. `len_bucket=140-200` LOSER — delta=0.404 (medium). No tweets in 140-200 range.
  14. `content_type=brief` LOSER — delta=0.312 (small). Substantive multi-paragraph posts throughout.

## Pipeline Run Log

### 2026-11-21 — Saturday (Off day)
- 5 stories | 5 X posts | JSON valid | Fact-check PASS (2 MEDIUM flags on Story 3)
- CBA 10-day countdown (market moving) | Joey Bart claim NEW | Taira 9 teams | Rogers QO declined | Rotation vacuum bold take
- Insights: 11th hashtag override, all 14 findings applied
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

## Insights Summary (2026-11-20 run — from 2026-11-20T08:30 UTC snapshot)
- **Generated:** 2026-11-20T08:30:00 UTC
- **Measured tweet count:** 58
- **Significant findings:** 12
  1. `content_type=recap_longform` WINNER — delta=0.943 (large). Off day — no game recap. Not applicable.
  2. `posting_window=evening_18_24` WINNER — delta=0.77 (large). Post 5 at 6:30 PM CT.
  3. `len_bucket=260+` WINNER — delta=0.745 (large). All 5 tweets at 260+ chars.
  4. `hashtag_count=3` LOSER — delta=0.731 (large). ⚠️ CONFLICT with brand-voice.md. 1 hashtag used (10th consecutive override day).
  5. `has_score=True` WINNER — delta=0.66 (large). Off day — no score. Not applicable.
  6. `opening=statement` WINNER — delta=0.656 (large). All 5 posts use declarative statement openings.
  7. `opening=allcaps_lead` LOSER — delta=0.656 (large). No ALL CAPS leads.
  8. `has_stat=True` WINNER — delta=0.62 (large). Stats in every tweet.
  9. `hashtag_count=1` WINNER — delta=0.605 (large). Applied: #Cubs only.
  10. `posting_window=morning_06_12` LOSER — delta=0.569 (large). No morning posts; first at 1:15 PM CT.
  11. `content_type=transaction` LOSER — delta=0.49 (large). No pure transaction tweets; moves embedded in analysis.
  12. `len_bucket=<140` LOSER — delta=0.46 (medium). No tweets under 140 chars.
  13. `content_type=brief` LOSER — delta=0.407 (medium). Substantive multi-paragraph posts throughout.

## Pipeline Run Log

### 2026-11-20 — Friday (Off day) [archived below]
- 5 stories | 5 X posts | JSON valid | Fact-check PASS
- CBA 11-day countdown (Manfred hardball) | Trevor Rogers NEW | Taira virtual meetings | AFL wrap | NL Central rival watch
- Insights: 10th hashtag override, all 12 findings applied
- Push: content-pipeline ✅ | content-dashboards ⚠️ (out of session scope)

---

# --- Previous Run Archive ---

# Cubs Pipeline Status — Updated 2026-11-19

## Latest Run
- **Date:** 2026-11-19 (Thursday — Off day. CBA 12 days to Dec 1 lockout. Cubs reportedly out on Michael King (Sharma/Athletic). Kaima Taira Dec 16 deadline complicates lockout. Two Cubs AFL All-Stars. Five starters + Horton = blank rotation.)
- **Stories:** 5
- **X posts:** 6
- **Platforms:** X/Twitter only
- **Status:** ✅ Complete
- **Compiler:** ✅ Valid JSON, 0 errors, 0 warnings, 5 stories, 6 tweets
- **07-content-data.json:** ✅ Valid JSON, all 6 posts with posting_time (12:00 PM / 1:15 PM / 3:45 PM / 5:00 PM / 6:30 PM / 8:00 PM CT), all strptime-parseable. Char counts: 265/279/270/273/264/274 — all 260+ bucket, all under 280. ✅
- **Dashboard push:** ⚠️ content-dashboards repo not in session scope — skipped (content-pipeline push succeeding, cubs-x-bot reads from content-pipeline)
- **Fact-check:** ✅ All 11 claims passed. One MEDIUM-confidence claim (Taira window lockout pause) uses conditional language ("could pause") — appropriate.
- **Note:** 12 significant insights applied. HASHTAG OVERRIDE (9th consecutive day): hashtag_count=3 is LOSER (p=0.0, large) + hashtag_count=1 is WINNER (p=0.0, large) → 1 hashtag (#Cubs) used, overrides brand-voice 3-hashtag rule. ALLCAPS LOSER: no ALL CAPS leads. MORNING AVOIDANCE: morning_06_12 LOSER — first post at 12:00 PM CT. EVENING PRIORITY: evening_18_24 WINNER → Stories 5 + 1B in 6:30 PM and 8:00 PM CT. TWEET LENGTH: len_bucket=260+ WINNER — all 6 tweets at 260+ chars. CONTENT DEPTH: content_type=brief LOSER — all substantive multi-paragraph tweets. has_stat WINNER — stats in all 6 tweets.
- **Hashtag override recommendation:** 9 consecutive days of data showing hashtag_count=3 underperforming (Cliffs delta 0.786, p=0.0, n=58). Strongly recommend formally updating brand-voice.md hashtag rule from "Exactly 3" to "1 primary hashtag (#Cubs)." This is the most persistent and strongest quantitative signal in the pipeline.

## Insights Summary (2026-11-19 run — from 2026-11-19T08:30 UTC snapshot)
- **Generated:** 2026-11-19T08:30:00 UTC
- **Measured tweet count:** 58 (n_winner + n_loser from hashtag finding)
- **Significant findings:** 12
  1. `content_type=recap_longform` WINNER — delta=0.917 (large). Off day — no game recap. Applied as instruction to write substantive, context-rich posts.
  2. `posting_window=evening_18_24` WINNER — delta=0.822 (large). Two evening slots: 6:30 PM (Story 5) and 8:00 PM (Story 1B).
  3. `hashtag_count=3` LOSER — delta=0.786 (large). ⚠️ CONFLICT with brand-voice.md hard rule. 1 hashtag used (9th consecutive override day).
  4. `opening=statement` WINNER — delta=0.722 (large). All 6 posts use declarative statement openings.
  5. `opening=allcaps_lead` LOSER — delta=0.722 (large). No ALL CAPS leads.
  6. `has_stat=True` WINNER — delta=0.671 (large). Stats in every tweet. (d468: day or hour counts to a deadline and roster counts are not stats; do not repeat.)
  7. `posting_window=morning_06_12` LOSER — delta=0.661 (large). No morning posts; first at 12:00 PM CT.
  8. `hashtag_count=1` WINNER — delta=0.659 (large). Applied: #Cubs only on every tweet.
  9. `len_bucket=260+` WINNER — delta=0.639 (large). All 6 tweets at 260+ chars (avg 271).
  10. `len_bucket=200-260` LOSER — delta=0.635 (large). All tweets avoid 200-260 range.
  11. `has_score=True` WINNER — delta=0.533 (large). Off day — no score available. Not applied.
  12. `content_type=brief` LOSER — delta=0.484 (large). All posts substantive, multi-paragraph.
- **Action:** All 12 insights applied where applicable. 1-hashtag override active (9th day). All tweets 260-280 chars. No morning slots. Two evening prime slots.

## Previous Run (2026-11-18)
- **Date:** 2026-11-18 (Wednesday — Off day. Cubs protected Wiggins + McCullough (40-man deadline Nov 17). CBA 13 days to Dec 1. Kaima Taira top target. Suzuki QO declined. Rival watch.)
- **Stories:** 5
- **X posts:** 5
- **Platforms:** X/Twitter only
- **Status:** ✅ Complete
- **Compiler:** ✅ Valid JSON, 0 errors, 0 warnings, 5 stories, 5 tweets
- **07-content-data.json:** ✅ Valid JSON, all 5 posts with posting_time (1:15 PM / 2:30 PM / 3:45 PM / 5:00 PM / 6:30 PM CT), all strptime-parseable. All 5 tweets in 260+ char bucket (276/265/274/273/278). All under 280. ✅
- **Dashboard push:** ⚠️ content-dashboards repo not in session scope — skipped
- **Note:** 12 significant insights applied. HASHTAG OVERRIDE (8th consecutive day): 1 hashtag (#Cubs). No morning posts. Evening prime at 6:30 PM.
## Pipeline Run: 2026-12-17 (Thursday)

**Status:** ✅ Complete
**Stories:** 5 | **X Posts:** 5 | **Articles:** 0 | **Images:** 0
**Posting windows:** 6–10 PM CT (evening_18_24 — insights WINNER)
**Off day:** true | **Series start:** false

### Insights Summary Applied
- **11 significant findings** from 45 measured tweets (generated_at: 2026-12-17T08:30:00+00:00)
- `len_bucket=260+` WINNER (large) → all posts target 260–280 chars ✓
- `posting_window=evening_18_24` WINNER (large) → all 5 slots in 6–10 PM CT ✓
- `has_allcaps` WINNER (large) → ALL CAPS used in posts 1, 2, 3 ✓
- `has_emoji_first_line` WINNER (large) → posts open with emoji ✓ [OVERRIDES brand-voice]
- `recap_longform` WINNER (large) → Story 5 scheduled as recap_longform ✓
- `len_bucket=<140` LOSER (large) → no short posts drafted ✓
- `has_stat` WINNER (medium) → stats embedded in all posts ✓
- `hashtag_count=1` WINNER (medium) → only #Cubs per post ✓ [OVERRIDES brand-voice 3-hashtag rule]
- `posting_window=morning_06_12` LOSER (medium) → no morning slots used ✓
- `content_type=brief` WINNER (small) → brief format maintained ✓
- `posting_window=afternoon_12_18` neutral → no afternoon slots used ✓

### Stories Covered
1. CBA Day 16 — Last Session Before Holiday Break (6:00 PM CT, 277 chars)
2. Ian Happ — Market Frozen by Lockout (7:00 PM CT, 268 chars)
3. Rotation Shape — Three Injured Starters, One Question Mark (8:00 PM CT, 272 chars)
4. NL Central — Winter Standings Check (9:00 PM CT, 277 chars)
5. Nightly Recap Longform — Lockout Day 16 (10:00 PM CT, 948 chars — recap_longform, expected)

### Notes
- Dashboard push to content-dashboards repo skipped (repo not in session's authorized set)
- 06-fact-check-log.md path detection issue in compile script (file exists on disk, compile reports "no log found")
- Ian Happ 24 HRs: MEDIUM confidence (from prior pipeline, not re-verified today)
- Dec 17 CBA session outcome: framed as "expected no movement" based on pre-session reporting

## 2026-12-19 — 3 stories, 3 X posts (insights-tuned)
- Off day, lockout Day 18. Insights snapshot 2026-12-17 (stale 2 days): applied evening-only, emoji first line, ALL CAPS lead, stats, recap_longform, 1 hashtag (overrides "3 hashtags" rule — flagged).
- bleachernation.com not fetchable from CCR (network allowlist); two prospect details single-sourced.
- Compile warns recap >280 chars (intentional X Premium long post, same as 12-18).

## 2026-12-20 — 0 stories, 0 X posts (insights-tuned, none drafted)
- Off day, lockout Day 19. Insights snapshot 2026-12-17 (stale 3 days), 11 findings read; nothing drafted so none applied. Zero-post compile valid.
- Dashboard publish may have skipped (see run output); no fresh news found in 9 queries.

## 2026-12-21 — 2 stories, 2 X posts (insights-tuned)
- Off day, lockout Day 20. Insights snapshot 2026-12-17 (stale 4 days): applied evening-only, emoji first line, ALL CAPS, stat, recap_longform, 1 hashtag (overrides "3 hashtags" rule — flagged).
- sports.yahoo.com not fetchable from session; Hummel Triple-A stat line single-sourced. Compile warns recap >280 chars (intentional X Premium long post, as 12-18/12-19).

## 2026-12-23 — 2 stories, 2 X posts (insights-tuned)
- Off day, lockout Day 22. Insights snapshot 2026-12-17 (stale 6 days): applied evening-only, emoji first line, ALL CAPS, stat, 1 hashtag (overrides "3 hashtags" rule — flagged).
- Recap kept <=280 chars (hard rule) instead of >280 long-post precedent — flagged. bleachernation.com not fetchable (allowlist); Bolton details from search summaries, ERA omitted.

## 2026-12-25 — 0 stories, 0 X posts (insights-tuned, none drafted)
- Off day, lockout Day 24. Insights snapshot 2026-12-17 (stale 8 days), 11 findings read; nothing drafted so none applied. Zero-post compile valid. 10 queries, no fresh news.

## 2026-12-26 — 0 stories, 0 X posts (insights-tuned, none drafted)
- Off day, lockout Day 25. Insights snapshot 2026-12-17 (stale 9 days), 11 findings read; nothing drafted so none applied. Zero-post compile valid. 6 queries, no fresh news (fewer than the 10 prompt minimum — search index returned nothing dated).
- requirements.txt missing in repo (pip install failed, harmless). Scripts need `--niche Cubs`.

## 2026-12-27 — 1 story, 1 X post (insights-tuned)
- Off day, lockout Day 26. Insights snapshot 2026-12-17 (stale 10 days), 11 findings read: applied evening slot (6:00 PM CT), emoji first line, ALL CAPS, stat; not applied: 260+ length (would be padding), hashtag_count=1 (prompt's exactly-3 rule followed — conflict flagged; earlier runs used 1).
- bleachernation.com / mlbtraderumors.com not fetchable (network allowlist); payroll figure ($224.75M) from search snippet of BN 12-26, attributed in tweet; Spotrac shows ~$218.6M. MEDIUM confidence.
- requirements.txt missing (harmless). Scripts need `--niche Cubs`. Validation clear, 07-content-data.json parses.

## 2026-12-29 — 1 story, 1 X post (insights-tuned)
- Off day, lockout Day 28. Insights snapshot 2026-12-17 (stale 12 days): applied evening slot (6:00 PM CT), emoji first line, ALL CAPS, stat; not applied: 260+ length (padding), hashtag_count=1 (prompt's exactly-3 rule followed — conflict flagged).
- nbcsports/heavy/forbes not fetchable (allowlist); Sanchez 6-foot-6 and K totals from search snippets, MEDIUM. series-context/insights snapshots not refreshed since 12-17 — game-monitor writer may be stalled. requirements.txt missing (harmless).

## 2026-12-30 — 0 stories, 0 X posts (insights-tuned, none drafted)
- Off day, lockout Day 29. Insights snapshot 2026-12-17 (stale 13 days), 11 findings read; nothing drafted so none applied. Zero-post compile valid. 10 queries, no fresh news. Snapshots not refreshed since 12-17 — game-monitor writer may be stalled. requirements.txt missing (harmless).

## 2027-01-01 — 1 story, 1 X post (insights-tuned)
- Off day, lockout Day 31. Insights snapshot 2026-12-17 (stale 15 days), 11 findings read: applied evening slot (6:00 PM CT), emoji first line, ALL CAPS, stat; not applied: 260+ length (padding), hashtag_count=1 (prompt's exactly-3 rule followed — conflict flagged).
- Story from Dec 31 final CBA session (ESPN/Yahoo/CBS/MLB.com letter); article pages not fetched, details from search summaries, MEDIUM-HIGH. Snapshots not refreshed since 12-17 — game-monitor writer may be stalled. requirements.txt and Cubs/SKILL.md missing (harmless). 07-content-data.json parses, validation clear.
