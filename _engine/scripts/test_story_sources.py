"""Tests for stories[].sources[] harvesting (story_sources.py + compiler wiring).

Offline only: every test builds a temporary content folder. Runs under pytest
OR standalone: `python test_story_sources.py`.

Contract (springs-daily PR #338 parenting ingest):
  stories[].sources = [{"name": str, "url": "http(s)://...", "official": bool}, ...]
Extra keys are allowed (ingest ignores them). URLs must come from the material;
nothing is invented. Evergreen stories may have an empty list.
"""

import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import story_sources as ss  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "compile_content_data", os.path.join(_HERE, "compile-content-data.py"))
ccd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ccd)


BRIEF = """# Daily Brief

### STORY 1: CPSC Recalls Nursing Pillows
- **Tier:** 1
- **Posting window:** 8:00 AM MT

### STORY 2: 10 Ways to Make Bedtime Easier
- **Tier:** 3
- **Posting window:** 12:00 PM MT

### STORY 3: AAP Flu Shot Guidance
- **Tier:** 2
- **Posting window:** 3:00 PM MT

## Publishing Schedule
| Time | Description | Type |
|------|-------------|------|
| 8:00 AM | Story 1 | X |
"""

# Mixed header styles on purpose ("## Story", "### STORY") as seen in Parenting.
RESEARCH = """# Research Notes

## Story 1: CPSC Recalls Nursing Pillows

**Sources:**
- Denver7: "Nursing pillows recalled" — https://www.denver7.com/news/nursing-pillows-recalled
- CPSC.gov recall listing: https://www.cpsc.gov/Recalls/2027/Kikea-Nursing-Pillows.
- CPSC.gov: Baby Brezza sterilizer recall (no URL captured)
- Duplicate: http://cpsc.gov/Recalls/2027/Kikea-Nursing-Pillows/

## Story 2: 10 Ways to Make Bedtime Easier

**Sources:**
- General parenting knowledge (no link)

### STORY 3: AAP Flu Shot Guidance

**Sources:**
- [AAP policy statement](https://publications.aap.org/pediatrics/article/doi/10.1542/peds.2026-078778)
- Pikes Peak Pediatrics clinic schedule [OFFICIAL]: https://www.pikespeakpeds.example.com/flu-clinic

## Appendix
- Unrelated link https://www.example.com/not-a-story-source
"""

ARTICLE_1 = """<article><header><h1>CPSC Recalls Nursing Pillows</h1></header>
<p>See the <a href="https://www.cpsc.gov/Recalls/2027/Kikea-Nursing-Pillows">CPSC recall notice</a>
and our <a href="https://springsdaily.com/events/this-weekend">weekend list</a>.</p>
<p>Also covered by <a href="https://www.koaa.com/news/pillows">KOAA</a>.</p>
</article>"""


class _FolderCase(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="story-sources-")
        os.makedirs(os.path.join(self.dir, "articles"))
        self._write("00-daily-brief.md", BRIEF)
        self._write("01-research-notes.md", RESEARCH)
        self._write("articles/article-01-cpsc-recalls-nursing-pillows.html", ARTICLE_1)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def _write(self, rel, text):
        with open(os.path.join(self.dir, rel), "w", encoding="utf-8") as f:
            f.write(text)

    def harvest(self, **kw):
        return ss.harvest_story_sources(self.dir, ss.parse_host_list("springsdaily.com"), **kw)


class PayloadShapeTests(_FolderCase):
    def test_every_source_has_name_url_official(self):
        for num, sources in self.harvest().items():
            for s in sources:
                self.assertIsInstance(s["name"], str)
                self.assertTrue(s["name"].strip(), s)
                self.assertRegex(s["url"], r"^https?://")
                self.assertIsInstance(s["official"], bool)

    def test_extra_fields_are_plain_json(self):
        # Extra keys (found_in/title/publisher) are allowed and must serialize.
        json.dumps(self.harvest())

    def test_compiled_json_has_sources_list_on_every_story(self):
        brief_stories, schedule = ccd.parse_daily_brief(BRIEF)
        source_map = self.harvest()
        data = ccd.assemble_json({"platforms": ["x"]}, "2026-11-11", brief_stories, schedule,
                                 {}, {}, {}, {}, {}, {}, source_map)
        by_num = {s["story_num"]: s for s in data["stories"]}
        self.assertEqual(set(by_num), {1, 2, 3})
        for s in data["stories"]:
            self.assertIsInstance(s["sources"], list)
        self.assertTrue(by_num[1]["sources"])
        self.assertEqual(by_num[2]["sources"], [])

    def test_assemble_without_source_map_is_backward_compatible(self):
        brief_stories, schedule = ccd.parse_daily_brief(BRIEF)
        data = ccd.assemble_json({"platforms": ["x"]}, "2026-11-11", brief_stories, schedule,
                                 {}, {}, {}, {}, {})
        self.assertTrue(all(s["sources"] == [] for s in data["stories"]))


class OfficialPreferenceTests(_FolderCase):
    def test_official_first_then_news(self):
        s1 = self.harvest()[1]
        flags = [s["official"] for s in s1]
        self.assertEqual(flags, sorted(flags, reverse=True), s1)
        self.assertEqual(ss.host_of(s1[0]["url"]), "cpsc.gov")
        self.assertIn("denver7.com", [ss.host_of(s["url"]) for s in s1])

    def test_dedupe_by_url_merges_origins(self):
        s1 = self.harvest()[1]
        cpsc = [s for s in s1 if ss.host_of(s["url"]) == "cpsc.gov"]
        self.assertEqual(len(cpsc), 1, cpsc)
        self.assertIn("01-research-notes.md", cpsc[0]["found_in"])
        self.assertTrue(any(o.startswith("articles/") for o in cpsc[0]["found_in"]))

    def test_trailing_punctuation_trimmed_not_rewritten(self):
        urls = [s["url"] for s in self.harvest()[1]]
        self.assertIn("https://www.cpsc.gov/Recalls/2027/Kikea-Nursing-Pillows", urls)

    def test_official_host_rules(self):
        yes = ["https://www.cdc.gov/flu", "https://army.mil/x", "https://uccs.edu/a",
               "https://co.us/x", "https://www.d11.org/bond", "https://asd20.org",
               "https://www.elpasoco.com/x", "https://elpasocountyhealth.org/flu",
               "https://ppld.org", "https://www.csu.org/", "https://publications.aap.org/x",
               "https://www.healthychildren.org/x", "https://www.who.int/x",
               "https://coloradosprings.gov/news/x"]
        no = ["https://www.denver7.com/x", "https://gazette.com/x", "https://notd11.org/x",
              "https://d11.org.evil.com/x", "https://cpsc.gov.example.com/x"]
        for u in yes:
            self.assertTrue(ss.is_official_host(u), u)
        for u in no:
            self.assertFalse(ss.is_official_host(u), u)

    def test_official_marker_vouches_for_unlisted_host(self):
        s3 = self.harvest()[3]
        clinic = [s for s in s3 if "pikespeakpeds" in s["url"]][0]
        self.assertTrue(clinic["official"])
        self.assertNotIn("OFFICIAL", clinic["name"])

    def test_markdown_link_label_used_as_name(self):
        s3 = self.harvest()[3]
        aap = [s for s in s3 if "publications.aap.org" in s["url"]][0]
        self.assertEqual(aap["name"], "AAP policy statement")
        self.assertTrue(aap["official"])

    def test_cap(self):
        self.assertLessEqual(len(self.harvest(max_sources=2)[1]), 2)
        cands = [ss._make("https://news%d.example.com/a" % i, "", "", "", "x", False)
                 for i in range(20)]
        cands.append(ss._make("https://www.cpsc.gov/Recalls/a", "", "", "", "x", False))
        out = ss.rank_and_cap(cands, max_sources=5)
        self.assertEqual(len(out), 5)
        self.assertTrue(out[0]["official"])


class NeverInventTests(_FolderCase):
    def _all_material(self):
        text = ""
        for root, _, files in os.walk(self.dir):
            for f in files:
                with open(os.path.join(root, f), encoding="utf-8") as fh:
                    text += fh.read()
        return text

    def test_every_url_is_literally_in_the_material(self):
        material = self._all_material()
        for sources in self.harvest().values():
            for s in sources:
                self.assertIn(s["url"], material, s)

    def test_bare_domain_mention_produces_no_url(self):
        # "CPSC.gov: Baby Brezza ..." has no http(s) URL -> nothing for it.
        urls = [s["url"] for s in self.harvest()[1]]
        self.assertFalse(any("brezza" in u.lower() for u in urls))
        self.assertNotIn("https://cpsc.gov", urls)
        self.assertNotIn("https://www.cpsc.gov", urls)

    def test_no_material_no_sources(self):
        empty = tempfile.mkdtemp(prefix="story-sources-empty-")
        try:
            with open(os.path.join(empty, "01-research-notes.md"), "w", encoding="utf-8") as f:
                f.write("## Story 1: Recall\n\n**Sources:**\n- CPSC.gov recall listing\n- cdc.gov\n")
            self.assertTrue(all(v == [] for v in ss.harvest_story_sources(empty).values()))
        finally:
            shutil.rmtree(empty, ignore_errors=True)

    def test_evergreen_story_stays_empty(self):
        self.assertEqual(self.harvest().get(2, []), [])

    def test_self_links_excluded(self):
        for sources in self.harvest().values():
            for s in sources:
                self.assertNotIn("springsdaily.com", s["url"])

    def test_non_story_sections_not_attributed(self):
        for sources in self.harvest().values():
            for s in sources:
                self.assertNotIn("not-a-story-source", s["url"])


class ConfigTests(unittest.TestCase):
    def test_exclude_hosts_from_config(self):
        hosts = ss.exclude_hosts_from_config({
            "source_exclude_hosts": "springsdaily.com, www.other.example",
            "github_pages_url": "https://fangearhq-boop.github.io/cos-parenting",
        })
        self.assertEqual(hosts, {"springsdaily.com", "other.example", "fangearhq-boop.github.io"})

    def test_parenting_config_excludes_springsdaily(self):
        root = os.path.dirname(os.path.dirname(_HERE))
        cfg = ccd.load_niche_config(os.path.join(root, "Parenting"))
        self.assertIn("springsdaily.com", ss.exclude_hosts_from_config(cfg))

    def test_header_styles(self):
        text = ("## Story 1: a\nhttps://a.gov/1\n### STORY 2: b\nhttps://b.gov/2\n"
                "### Story 3 — c\nhttps://c.gov/3\n## STORY 4A: d\nhttps://d.gov/4\n")
        parts = ss.split_by_story(text)
        self.assertEqual(sorted(parts), [1, 2, 3, 4])
        for n, part in parts.items():
            self.assertEqual(len(re.findall(r"https://", part)), 1, (n, part))


# ---------------------------------------------------------------------------
# d465 (Steve, 2026-12-01): "Facts engine: yes, Fanrecap is discovery only -
# every fact confirmed by another source." Spec G1..G6 on content-pipeline
# PR #31. Expected values are literals.
# ---------------------------------------------------------------------------

class FanrecapClassifierTests(unittest.TestCase):
    def test_literals(self):
        cases = [
            ("https://fanrecap.com/chicago-cubs/a--b", True),
            ("http://FANRECAP.COM/x", True),
            ("https://cubs.fanrecap.com/x", True),
            ("Fanrecap.com", True),
            ("https://files.fanbeat.win/art/x.avif", True),
            ("Fanrecap", True),
            ("FanRecap", True),
            ("Fan Recap", True),
            ("ESPN", False),
            ("https://www.mlb.com/news/x", False),
            ("https://fanrecap.com.evil.example/x", False),
            ("@CubsFanRecap", False),
            ("", False),
            (None, False),
        ]
        for text, expected in cases:
            self.assertIs(ss.is_fanrecap(text), expected, text)


LOG_SOURCE = """# Fact-Check Log

| Claim | Source | Verified? | Notes |
|-------|--------|-----------|-------|
| Cubs added a lefty reliever | Fanrecap.com | ✅ HIGH | one article |
| Boyd is a free agent | Fanrecap, MLB.com | ✅ HIGH | two |
| Game 1 is Monday | Series-context snapshot | ✅ HIGH | snapshot |
"""

LOG_VERIFICATION = """| Claim | Confidence | Verification | Status |
|-------|-----------|-------------|--------|
| Sato signed 6-year, $120M deal | HIGH | ESPN + ABC News/AP Wire (Nov 27, 2026) | ✅ PASS |
| Sato hit 39 HR | HIGH | FanRecap + multiple outlets | ✅ PASS |
| Sato is a Triple Crown winner | HIGH | Same sources above; Fanrecap | ✅ PASS |
| Sato projection | MEDIUM | Fanrecap | ⚠️ FLAGGED MEDIUM |
"""

LOG_GENERATED = """| Priority | Type | Claim | Context | Source | Result | Notes |
|---|---|---|---|---|---|---|
| 1 | stat | Busch hit 34 HR | Story 2 | https://fanrecap.com/chicago-cubs/busch--b | ✅ VERIFIED | |
| 1 | stat | PCA has 45 HR | Story 3 | https://fanrecap.com/chicago-cubs/pca--p, https://www.mlb.com/player/691718 | ✅ VERIFIED | |
| 2 | date | Opening day is March 26 | Story 4 | Fanrecap | ❌ INCORRECT | fixed |
"""


class FanrecapOnlyRowsTests(unittest.TestCase):
    def test_fanrecap_only_verified_row_is_flagged(self):
        self.assertEqual(ss.fanrecap_only_rows(LOG_SOURCE), ["Cubs added a lefty reliever"])
        self.assertEqual(ss.fanrecap_only_rows(LOG_GENERATED), ["Busch hit 34 HR"])

    def test_fanrecap_plus_independent_is_not_flagged(self):
        text = (
            "| Claim | Sources | Status |\n|---|---|---|\n"
            "| Boyd signed | Fanrecap, ESPN | ✅ PASS |\n"
            "| PCA 45 HR | https://fanrecap.com/x; https://www.mlb.com/y | ✅ PASS |\n"
        )
        self.assertEqual(ss.fanrecap_only_rows(text), [])

    def test_unnamed_parts_do_not_confirm_next_to_fanrecap(self):
        self.assertEqual(
            ss.fanrecap_only_rows(LOG_VERIFICATION),
            ["Sato hit 39 HR", "Sato is a Triple Crown winner"],
        )
        no_fanrecap = "| Claim | Source | Status |\n|---|---|---|\n| X | multiple outlets | ✅ PASS |\n"
        self.assertEqual(ss.fanrecap_only_rows(no_fanrecap), [])

    def test_unverified_rows_are_not_flagged(self):
        text = (
            "| Claim | Source | Result |\n|---|---|---|\n"
            "| A | Fanrecap | ⚠️ UNVERIFIED |\n"
            "| B | Fanrecap | ❌ FAIL |\n"
            "| C | Fanrecap | pending |\n"
        )
        self.assertEqual(ss.fanrecap_only_rows(text), [])

    # Round-1 review classes (R1-01..R1-07): one invariant table per class.

    def test_every_evidence_column_is_read(self):
        """R1-01: Source 1/Source 2, Primary Source/Cross-Ref, Verification beside Source."""
        text = (
            "| Claim | Source 1 | Source 2 | Confidence |\n|---|---|---|---|\n"
            "| A | Search result (Bleed Cubbie Blue) | Fanrecap.com | HIGH |\n"
            "| B | — | Fanrecap | HIGH |\n"
            "| C | Fanrecap | ESPN | HIGH |\n"
            "\n| Claim | Primary Source | Cross-Ref | Status |\n|---|---|---|---|\n"
            "| D | Fanrecap | MLB.com | ✓ PASS |\n"
            "| E | Fanrecap | — | ✓ PASS |\n"
            "\n| Claim | Source | Verification | Verification Status |\n|---|---|---|---|\n"
            "| F | ESPN | Fanrecap | PASS |\n"
            "| G | Fanrecap | checked again | PASS |\n"
        )
        self.assertEqual(ss.fanrecap_only_rows(text), ["B", "E", "G"])

    def test_verdict_words(self):
        """R1-02: passed unless the verdict column is explicitly negative; notes do not decide."""
        text = (
            "| Claim | Source | Status | Notes |\n|---|---|---|---|\n"
            "| A | Fanrecap | ✅ PASS | FAIL in previous draft |\n"
            "| B | Fanrecap | PENDING | Prior draft PASS |\n"
            "| C | Fanrecap | NOT VERIFIED | |\n"
            "| D | Fanrecap | NOT CONFIRMED | |\n"
            "| E | Fanrecap | ✓ HIGH CONFIDENCE | |\n"
            "| F | Fanrecap | CORRECTED | |\n"
            "| G | Fanrecap | Verified | |\n"
            "| H | Fanrecap | HIGH | |\n"
            "| I | Fanrecap | ❌ INCORRECT | |\n"
        )
        self.assertEqual(ss.fanrecap_only_rows(text), ["A", "E", "F", "G", "H"])

    def test_citation_tokens_and_hosts(self):
        """R1-03: links, query strings, formatting, quoted headlines, host identity."""
        self.assertTrue(ss.is_fanrecap("[Fanrecap](https://fanrecap.com/chicago-cubs/Article-A)"))
        self.assertTrue(ss.is_fanrecap("Fan**recap**"))
        self.assertFalse(ss.is_fanrecap("https://www.fanrecap.com7/story"))
        self.assertFalse(ss.is_fanrecap("https://www.espn.com/x?ref=fanrecap.com"))
        self.assertEqual(ss.independent_sources("https://www.espn.com/x?ref=fanrecap.com"), ["espn.com"])
        rows = [
            ("[Fanrecap](https://fanrecap.com/chicago-cubs/Article-A)", True),
            ("https://fanrecap.com/chicago-cubs/only?s=bleedcubbieblue.com", True),
            ('FanRecap: "Cubs, Rogers & Boyd Agree To Terms"', True),
            ("Fan**recap**", True),
            ("Fanrecap.com/ESPN", True),
            ("Fanrecap.com / ESPN", False),
            ("Fanrecap; https://www.mlb.com/news/x", False),
        ]
        for source, flagged in rows:
            text = f"| Claim | Source | Status |\n|---|---|---|\n| X | {source} | PASS |\n"
            self.assertEqual(ss.fanrecap_only_rows(text), ["X"] if flagged else [], source)

    def test_independent_attribution(self):
        """R1-04: placeholders, data, dates and unchecked citations never confirm."""
        rows = [
            ("Fanrecap; AI summary", True),
            ("Fanrecap; See Nov 27", True),
            ("Fanrecap, Nov 27", True),
            ("Fanrecap; 1.81 ERA", True),
            ("Fanrecap; ESPN lookup pending", True),
            ("Fanrecap; not verified via ESPN", True),
            ("Fanrecap; Search result (ESPN)", False),
            ("Fanrecap; Other reporting (ESPN)", False),
            ("Fanrecap, espn", False),
            ("Fanrecap; MLB Stats API lookup", False),
        ]
        for source, flagged in rows:
            text = f"| Claim | Source | Status |\n|---|---|---|\n| X | {source} | PASS |\n"
            self.assertEqual(ss.fanrecap_only_rows(text), ["X"] if flagged else [], source)

    def test_unfilled_rows_and_copy_columns_are_not_evidence(self):
        """Extractor rows (empty Result) and the quoted copy in Context are not passes or sources."""
        text = (
            "| Priority | Type | Claim | Context | Source | Result | Notes |\n"
            "|---|---|---|---|---|---|---|\n"
            "| HIGH | Date | May 28 | per F1 Fanrecap May 28 pipeline | | | |\n"
            "| HIGH | Stat | 9th | #F1Fanrecap copy | Fanrecap | ✅ VERIFIED | |\n"
            "| HIGH | Stat | 10th | F1 Fanrecap copy | Formula1.com | ✅ VERIFIED | |\n"
        )
        self.assertEqual(ss.fanrecap_only_rows(text), ["9th"])

    def test_table_boundaries(self):
        """R1-05: escaped pipes, no outer pipes, empty cells keep column positions."""
        piped = "| Claim | Source | Status |\n|---|---|---|\n| A \\| B | Fanrecap | PASS |\n"
        bare = "Claim | Source | Status\n---|---|---\nA \\| B | Fanrecap | PASS\n"
        empty = "| Claim | Note | Source | Status |\n|---|---|---|---|\n| A | | Fanrecap | PASS |\n"
        self.assertEqual(ss.fanrecap_only_rows(piped), ["A | B"])
        self.assertEqual(ss.fanrecap_only_rows(bare), ["A | B"])
        self.assertEqual(ss.fanrecap_only_rows(empty), ["A"])

    def test_cli_script_entry_point(self):
        """R1-06/R1-07: the real script, its exit codes, and coverage messages."""
        import subprocess
        script = os.path.join(_HERE, "story_sources.py")
        tmp = tempfile.mkdtemp(prefix="fanrecap-cli-")
        try:
            cases = {
                "bad.md": (LOG_SOURCE, 2, '"Cubs added a lefty reliever"'),
                "good.md": ("| Claim | Source | Status |\n|---|---|---|\n| X | ESPN | PASS |\n",
                            0, "1 row(s) in 1 table(s) checked"),
                "empty.md": ("No tables here.\n", 2, "no claim table found"),
            }
            for name, (body, code, needle) in cases.items():
                path = os.path.join(tmp, name)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(body)
                run = subprocess.run([sys.executable, script, "--check-fanrecap", path],
                                     capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(run.returncode, code, (name, run.stdout))
                self.assertIn(needle, run.stdout, name)
            missing = subprocess.run([sys.executable, script, "--check-fanrecap",
                                      os.path.join(tmp, "missing.md")],
                                     capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(missing.returncode, 2)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # Round-2 review classes (R2-01..R2-04): literal inputs from the r2 reviews.

    def test_r2_01_sources_in_the_verdict_cell(self):
        """R2-01: Nov 24 `Claim | Type | Verification Status` writes the sources into
        the verdict cell. Tweet / Used In columns quote copy, never a source."""
        nov24 = (
            "| Claim | Type | Verification Status |\n"
            "|-------|------|---------------------|\n"
            "| A | Superlative/historical | ✅ VERIFIED via Fanrecap |\n"
            "| B | Superlative | ✅ VERIFIED — consistent across MLBTR, prior pipeline, "
            "all search results cite \"first since Murakami 2022\" |\n"
            "| C | Stat-backed framing | ✅ VERIFIED — editorial framing of a verified stat |\n"
            "| D | Superlative | ✅ VERIFIED — Fanrecap recap |\n"
        )
        self.assertEqual(ss.fanrecap_only_rows(nov24), ["A", "D"])
        copy_cols = (
            "| Claim | Tweet Text | Source | Status |\n|---|---|---|---|\n"
            "| E | Per ESPN, the Cubs signed Sato | Fanrecap | PASS |\n"
            "\n| Claim | Tweet | Used In | Source | Status |\n|---|---|---|---|---|\n"
            "| F | ESPN says yes | ESPN thread | Fanrecap | PASS |\n"
            "| G | Fanrecap had it first | Tweet 2 | ESPN | PASS |\n"
        )
        self.assertEqual(ss.fanrecap_only_rows(copy_cols), ["E", "F"])

    def test_r2_02_verdict_head_decides_not_its_explanation(self):
        """R2-02: the verdict is the head of the cell; a note after it does not undo it."""
        dec1 = (
            "| Claim | Source | Confidence | Status |\n|-------|--------|------------|--------|\n"
            "| \"Cubs did their part: Sato, Rogers, Itoh, Yarbrough\" | Fanrecap | HIGH | "
            "PASS — Note: Itoh physical pending, so \"done\" slightly overstates Itoh's status. |\n"
            "| B | Fanrecap | HIGH | PASS -- Note: Itoh physical pending |\n"
            "| C | Fanrecap | HIGH | CORRECTED (previous draft was incorrect) |\n"
            "| D | Fanrecap | HIGH | PASS (prior draft failed) |\n"
            "| E | Fanrecap | HIGH | ✅ VERIFIED: was FLAGGED in draft 1 |\n"
            "| F | Fanrecap | HIGH | UNCONFIRMED |\n"
            "| G | Fanrecap | HIGH | NOT YET VERIFIED |\n"
            "| H | Fanrecap | HIGH | PENDING — box score posts tonight |\n"
            "| I | Fanrecap | HIGH | ❌ FAIL — corrected in copy |\n"
        )
        self.assertEqual(ss.fanrecap_only_rows(dec1), [
            "\"Cubs did their part: Sato, Rogers, Itoh, Yarbrough\"", "B", "C", "D", "E"])

    def test_r2_03_host_comes_from_the_parsed_url(self):
        """R2-03: query text, path separators, link labels and headlines are not sources."""
        rows = [
            ("https://fanrecap.com/story?a=1&ref=espn.com", True),
            ("https://fanrecap.com/story;ref=espn.com", True),
            ("https://fanrecap.com/cubs+espn.com/x", True),
            ("fanrecap.com?ref=espn.com", True),
            ("fanrecap.com/story?a=1&b=mlb.com", True),
            ('Fanrecap: "Cubs trade, ESPN reacts"', True),
            ('Fanrecap; "ESPN.com"', True),
            ("[ESPN reacts](https://fanrecap.com/story)", True),
            ("Fanrecap; 01-research-notes.md", True),
            ("https://fanrecap.com/story?a=1; https://www.espn.com/mlb/story", False),
            ("[Fanrecap](https://fanrecap.com/x), [ESPN](https://www.espn.com/y)", False),
            ("Fanrecap; espn.com/mlb/story", False),
        ]
        for source, flagged in rows:
            text = f"| Claim | Source | Status |\n|---|---|---|\n| X | {source} | PASS |\n"
            self.assertEqual(ss.fanrecap_only_rows(text), ["X"] if flagged else [], source)
        self.assertEqual(ss.independent_sources("https://fanrecap.com/story?a=1&ref=espn.com"), [])
        self.assertEqual(ss.independent_sources("https://www.espn.com/x?ref=fanrecap.com&b=1"), ["espn.com"])

    def test_r2_04_absent_or_negated_attribution_does_not_confirm(self):
        """R2-04: unavailable, needed, speculative and jointly negated citations never
        count; the same outlets cited affirmatively do."""
        rows = [
            ("Fanrecap; ESPN unavailable", True),
            ("Fanrecap; ESPN paywalled", True),
            ("Fanrecap; box score needed", True),
            ("Fanrecap; possible ESPN source", True),
            ("Fanrecap; no confirmation from ESPN and MLB.com", True),
            ("Fanrecap; no ESPN or MLB.com confirmation", True),
            ("Fanrecap; could not reach ESPN, MLB.com", True),
            ("Fanrecap; the score matches the recap", True),
            ("Fanrecap; marquee signing per recap", True),
            ("Fanrecap; ESPN", False),
            ("Fanrecap; box score (MLB.com)", False),
            ("Fanrecap; confirmed by ESPN and MLB.com", False),
            ("Fanrecap; confirmed by ESPN (not MLB.com)", False),
            ("Fanrecap; ESPN, no discrepancies found", False),
        ]
        for source, flagged in rows:
            text = f"| Claim | Source | Status |\n|---|---|---|\n| X | {source} | PASS |\n"
            self.assertEqual(ss.fanrecap_only_rows(text), ["X"] if flagged else [], source)
        notes = ("| Claim | Source | Status | Notes |\n|---|---|---|---|\n"
                 "| X | Fanrecap | PASS | the score matches the recap |\n")
        self.assertEqual(ss.fanrecap_only_rows(notes), ["X"])

    def test_cli_exit_codes(self):
        tmp = tempfile.mkdtemp(prefix="fanrecap-check-")
        try:
            bad = os.path.join(tmp, "bad.md")
            good = os.path.join(tmp, "good.md")
            with open(bad, "w", encoding="utf-8") as fh:
                fh.write(LOG_SOURCE)
            with open(good, "w", encoding="utf-8") as fh:
                fh.write("| Claim | Source | Status |\n|---|---|---|\n| X | ESPN | ✅ PASS |\n")
            lines = []
            self.assertEqual(ss.check_fanrecap_log(bad, out=lines.append), 2)
            self.assertIn('"Cubs added a lefty reliever"', lines[0])
            self.assertEqual(ss.check_fanrecap_log(good, out=lines.append), 0)
            self.assertEqual(ss.check_fanrecap_log(os.path.join(tmp, "missing.md"), out=lines.append), 2)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
