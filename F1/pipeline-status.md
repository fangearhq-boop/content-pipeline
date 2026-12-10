# F1 Fanrecap — Pipeline Status

## Current Run: 2026-12-10 ✅ (Automated)

**Last run date:** 2026-12-10
**Steps completed:** 1-13 (all content steps), WordPress BLOCKED (proxy policy)
**Deploy info:** content-dashboards push blocked (proxy policy; not in session scope)

### Steps Status
- Steps 1-9: ✅ Research, daily brief, research notes, story analysis, X posts, FB posts, image concepts, 5 articles, image manifest
- Step 10: ✅ verify-facts.py — 5 stories, 18 claims, HIGH: 25; image manifest warnings (expected; imagn sourcing)
- Step 10b: ✅ compile-content-data.py — 5 stories, 8 tweets, 0 FB posts (known parsing issue), 5 articles
- Step 11: ✅ Image manifest created (not_started — imagn sourcing requires manual step)
- Step 12: ✅ Story history updated
- Step 13: ✅ generate-review-dashboard.py — 23 items
- Step 14b: ✅ generate-postplanner-export.py — 0 posts (known parsing issue)
- Step 14c: ✅ generate-postplanner-export.py --tobi — 0 posts (known parsing issue)
- Step 14d: ⚠️ publish-unified-dashboard.py — BLOCKED (proxy policy; content-dashboards not in session scope)
- Step 15: ⚠️ publish-to-wordpress.py — BLOCKED (proxy policy; known scheduler limitation)
- Git commit + push: ✅ via git remote with PAT

**Stories covered:**
1. T1 FOLLOW UP: Abu Dhabi test wrap — Hadjar fastest 1:24.870/113 laps, Ferrari PU failures (Ryan Calloway)
2. T1 NEW: 2027 F1 grid complete — 22 drivers 11 teams, Bearman/Haas, Cadillac debuts (Elena Voss)
3. T1 NEW: F1 2027 rule changes — PU split 60/40, exhaust wings banned, 4-day testing (Marcus Cole)
4. T2 NEW: McLaren extends Mercedes PU deal to 2030; Stella optimistic 2027 (Ryan Calloway)
5. T2 NEW: Mercedes "Macarena wing" aero test Abu Dhabi + 4-day pre-season testing (Elena Voss)

---

## Pipeline Run Log

### 2026-12-10 ✅ (Automated)
- Steps 1-9: Complete (research, daily brief, research notes, story analysis, X posts, FB posts, image concepts, 5 articles, image manifest)
- Step 10: verify-facts.py — 5 stories, 18 claims, HIGH: 25
- Step 10b: compile-content-data.py — 5 stories, 8 tweets, 0 FB posts, 5 articles
- Step 11: Image manifest (imagn sourcing, not_started expected)
- Step 12: Story history updated
- Step 13: generate-review-dashboard.py — 23 items
- Step 14b/c: generate-postplanner-export.py — 0 posts (known parsing issue)
- Step 14d: publish-unified-dashboard.py — BLOCKED (proxy policy)
- Step 15: publish-to-wordpress.py — BLOCKED (proxy policy)
- Git commit + push: via git remote with PAT

### 2026-12-09 ✅ (Automated)
- Steps 1-9: Complete (research, daily brief, research notes, story analysis, X posts, FB posts, image concepts, 5 articles, image manifest)
- Step 10: verify-facts.py — 5 stories, 16 claims, HIGH: 23
- Step 10b: compile-content-data.py — 5 stories, 7 tweets, 0 FB posts, 5 articles
- Step 11: Image manifest (imagn sourcing, not_started expected)
- Step 12: Story history updated
- Step 13: generate-review-dashboard.py — 22 items
- Step 14b/c: generate-postplanner-export.py — 0 posts (known parsing issue)
- Step 14d: publish-unified-dashboard.py — BLOCKED (proxy policy)
- Step 15: publish-to-wordpress.py — BLOCKED (proxy policy)
- Git commit + push: via git remote with PAT
