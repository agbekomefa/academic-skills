"""Tests for the search-strategy script (check_query.py). Standard library only.

Run from the repository root:  python -m unittest discover -s tests -v
"""
import csv
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(ROOT, "skills", "search-strategy", "scripts", "check_query.py")
EXAMPLE = os.path.join(ROOT, "examples", "synthetic-search")


def run(*args):
    return subprocess.run([sys.executable, "-I", *args], capture_output=True, text=True)


class Tmp(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.d = self.dir.name

    def tearDown(self):
        self.dir.cleanup()

    def path(self, name):
        return os.path.join(self.d, name)

    def write_text(self, name, text):
        p = self.path(name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        return p

    def write_csv(self, name, header, rows):
        p = self.path(name)
        with open(p, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(rows)
        return p


class TestSyntaxChecks(Tmp):
    def test_valid_queries_across_databases(self):
        cases = [
            ("scopus", 'TITLE-ABS-KEY(("mass timber" OR "cross-laminated timber") AND (adopt* W/3 barrier*)) AND NOT DOCTYPE(re)'),
            ("wos", 'TS=(("mass timber" OR "cross-laminated timber") AND (adopt* NEAR/3 barrier*))'),
            ("pubmed", '("mass timber"[tiab] OR "cross-laminated timber"[tiab]) AND (adopt*[tiab] OR "uptake barrier"[tiab:~3])'),
            ("sciencedirect", '("mass timber" OR "glulam") AND ("commercial building" OR office) AND (adoption OR barrier)'),
            ("ebsco", '(TI ("mass timber" OR glulam) OR AB ("mass timber" OR glulam)) AND (adopt* N3 barrier*)'),
            ("proquest", 'noft(("mass timber" OR glulam) AND (adopt* NEAR/3 barrier*))'),
            ("ieee", '("Document Title":"mass timber" OR "Abstract":"mass timber") AND ("Document Title":adopt* OR "Abstract":barrier*)'),
        ]
        for db, q in cases:
            with self.subTest(db=db):
                out = run(CHECK, "syntax", "--db", db, "--query", q)
                self.assertEqual(out.returncode, 0, f"{db}: {out.stdout}{out.stderr}")
                self.assertIn("Result: PASS", out.stdout)

    def test_unbalanced_parens_curly_quotes_and_unverified_fail(self):
        q = '(\u201cmass timber\u201d[tiab] OR "Wood"[MeSH Terms] [UNVERIFIED]) AND (adopt*[tiab]'
        out = run(CHECK, "syntax", "--db", "pubmed", "--query", q)
        self.assertEqual(out.returncode, 1)
        self.assertIn("curly quote", out.stdout)
        self.assertIn("[UNVERIFIED]", out.stdout)
        self.assertIn("unmatched opening parenthesis", out.stdout)

    def test_mixed_and_or_precedence_fails(self):
        q = '("mass timber" OR "glulam" AND "commercial building")'
        out = run(CHECK, "syntax", "--db", "generic", "--query", q)
        self.assertEqual(out.returncode, 1)
        self.assertIn("mixed unparenthesised AND/OR", out.stdout)

    def test_scopus_bare_not_and_near_leak_fail(self):
        q = 'TITLE-ABS-KEY(("mass timber" NEAR/3 building*) AND (adopt* OR barrier*) NOT residential)'
        out = run(CHECK, "syntax", "--db", "scopus", "--query", q)
        self.assertEqual(out.returncode, 1)
        self.assertIn("Scopus requires 'AND NOT'", out.stdout)
        self.assertIn("Scopus uses W/n", out.stdout)

    def test_wos_short_truncation_and_scopus_leak_fail(self):
        q = 'TS=((ab* W/2 timber) AND (adopt* OR uptake))'
        out = run(CHECK, "syntax", "--db", "wos", "--query", q)
        self.assertEqual(out.returncode, 1)
        self.assertIn("at least 3 characters", out.stdout)
        self.assertIn("Web of Science uses NEAR/n", out.stdout)

    def test_pubmed_lowercase_question_wildcard_and_short_truncation_fail(self):
        q = '("mass timber"[tiab] or organi?ation*[tiab]) AND car*[tiab]'
        out = run(CHECK, "syntax", "--db", "pubmed", "--query", q)
        self.assertEqual(out.returncode, 1)
        self.assertIn("non-uppercase Boolean operator", out.stdout)
        self.assertIn("does not support '?' or '$' wildcards", out.stdout)
        self.assertIn("at least 4 characters", out.stdout)

    def test_sciencedirect_boolean_limit_wildcards_and_proximity_fail(self):
        # 9 Boolean connectors + wildcard + proximity
        q = '(a OR b OR c OR d) AND (e OR f OR g) AND (h* NEAR/2 i OR j OR k)'
        out = run(CHECK, "syntax", "--db", "sciencedirect", "--query", q)
        self.assertEqual(out.returncode, 1)
        self.assertIn("at most 8 Boolean connectors", out.stdout)
        self.assertIn("does not support '*' or '?' wildcards", out.stdout)
        self.assertIn("does not support proximity operators", out.stdout)

    def test_ebsco_proquest_ieee_cross_database_leaks_fail(self):
        e = run(CHECK, "syntax", "--db", "ebsco", "--query", '(timber W/3 adopt*) AND (office OR hotel)')
        self.assertEqual(e.returncode, 1)
        self.assertIn("EBSCOhost proximity uses Nn or Wn", e.stdout)

        pq = run(CHECK, "syntax", "--db", "proquest", "--query", 'noft((timber W/3 adopt*) AND (office OR hotel))')
        self.assertEqual(pq.returncode, 1)
        self.assertIn("ProQuest proximity uses NEAR/n", pq.stdout)

        ie = run(CHECK, "syntax", "--db", "ieee", "--query", '("Document Title":ab* OR "Abstract":timber) AND (adopt* PRE/2 office)')
        self.assertEqual(ie.returncode, 1)
        self.assertIn("IEEE Xplore requires at least 3 characters", ie.stdout)
        self.assertIn("IEEE Xplore proximity uses NEAR/n or ONEAR/n", ie.stdout)

    def test_five_and_blocks_warns_and_strict_fails(self):
        q = '(a OR b) AND (c OR d) AND (e OR f) AND (g OR h) AND (i OR j)'
        w = run(CHECK, "syntax", "--db", "generic", "--query", q)
        self.assertEqual(w.returncode, 0, w.stdout)
        self.assertIn("5 top-level AND blocks", w.stdout)
        s = run(CHECK, "syntax", "--db", "generic", "--query", q, "--strict")
        self.assertEqual(s.returncode, 1)

    def test_quoted_lowercase_and_does_not_false_positive(self):
        q = 'TITLE-ABS-KEY(("oil and gas" OR "research and development") AND ("not for profit" OR "small or medium"))'
        out = run(CHECK, "syntax", "--db", "scopus", "--query", q)
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn("Result: PASS", out.stdout)

    def test_bare_acronym_warns_unless_proximity_constrained(self):
        bare = 'TITLE-ABS-KEY(("technology acceptance model" OR TAM OR "BIM") AND (manufactur* OR factory))'
        w = run(CHECK, "syntax", "--db", "scopus", "--query", bare)
        self.assertEqual(w.returncode, 0, w.stdout)
        self.assertIn("bare short uppercase acronym(s) found (TAM, BIM)", w.stdout)
        s = run(CHECK, "syntax", "--db", "scopus", "--query", bare, "--strict")
        self.assertEqual(s.returncode, 1)

        prox = 'TITLE-ABS-KEY(("technology acceptance model" OR (TAM W/5 (accept* OR adopt*))) AND (manufactur* OR factory))'
        ok = run(CHECK, "syntax", "--db", "scopus", "--query", prox, "--strict")
        self.assertEqual(ok.returncode, 0, ok.stdout)
        self.assertNotIn("bare short uppercase acronym", ok.stdout)

    def test_grouped_proximity_acronyms_pass_while_genuine_bare_occurrences_warn(self):
        # Grouped OR operands adjacent to proximity operators (left or right side, nested parens)
        guarded_cases = [
            ("scopus", 'TITLE-ABS-KEY(("technology acceptance" OR ((TAM OR TAM2 OR TAM3) W/5 (accept* OR adopt* OR model*))) AND (manufactur* OR factory))'),
            ("wos", 'TS=(("technology acceptance" OR ((TAM OR TAM2 OR TAM3) NEAR/5 (accept* OR adopt* OR model*))) AND (manufactur* OR factory))'),
            ("wos", 'TS=(((accept* OR adopt*) NEAR/5 ("TAM" OR TAM2)) AND (manufactur* OR factory))'),
            ("scopus", 'TITLE-ABS-KEY(((((TAM OR TAM2)) W/5 accept*) OR "technology acceptance model") AND (manufactur* OR factory))'),
            ("ebsco", '(TI ((TAM OR TAM2) N5 (accept* OR adopt*))) AND (TI (manufactur* OR factory))'),
        ]
        for db, q in guarded_cases:
            with self.subTest(db=db, q=q):
                out = run(CHECK, "syntax", "--db", db, "--query", q, "--strict")
                self.assertEqual(out.returncode, 0, f"{db}: {out.stdout}{out.stderr}")
                self.assertNotIn("bare short uppercase acronym", out.stdout)

        # Same acronym guarded once AND bare elsewhere in the query must still warn
        mixed = 'TITLE-ABS-KEY((((TAM OR TAM2) W/5 accept*) OR TAM) AND (manufactur* OR factory))'
        m_out = run(CHECK, "syntax", "--db", "scopus", "--query", mixed, "--strict")
        self.assertEqual(m_out.returncode, 1)
        self.assertIn("bare short uppercase acronym(s) found (TAM)", m_out.stdout)

        # Bare acronym inside an OR group NOT adjacent to proximity must still warn, while a separate guarded acronym does not
        non_prox_or = 'TITLE-ABS-KEY(("technology acceptance" OR TAM OR ((BIM OR "BIM2") W/5 adopt*)) AND (manufactur* OR factory))'
        np_out = run(CHECK, "syntax", "--db", "scopus", "--query", non_prox_or)
        self.assertEqual(np_out.returncode, 0, np_out.stdout)
        self.assertIn("bare short uppercase acronym(s) found (TAM)", np_out.stdout)
        self.assertNotIn("BIM", np_out.stdout)

        # Acronym separated from a proximity operator by AND inside the same group is not guarded
        and_inside = 'TITLE-ABS-KEY(((TAM AND manufactur*) W/5 accept*) AND factory)'
        ai_out = run(CHECK, "syntax", "--db", "scopus", "--query", and_inside, "--strict")
        self.assertEqual(ai_out.returncode, 1)
        self.assertIn("bare short uppercase acronym(s) found (TAM)", ai_out.stdout)


class TestAuditExport(Tmp):
    def test_csv_audit_reports_filters_keywords_and_acronym_noise(self):
        exp = self.write_csv(
            "pilot.csv",
            ["EID", "Title", "Abstract", "Author Keywords", "Document Type", "Language", "Year"],
            [
                ["E1", "Employee technology acceptance in Industry 5.0 factories",
                 "Survey of operators using TAM and perceived usefulness in manufacturing.",
                 "Technology acceptance model; Industry 5.0; Operator 4.0", "Article", "English", "2025"],
                ["E2", "Thermal activity monitor TAM analysis of polymer curing",
                 "Calorimetric measurements using a thermal activity monitor in factory QA.",
                 "Thermal activity monitor; Polymers", "Article", "English", "2024"],
                ["E3", "Test access mechanism TAM optimisation for chip manufacturing",
                 "Hardware testing architecture using TAM scan chains.",
                 "Test access mechanism; Semiconductor testing", "Book Chapter", "German", "2023"],
            ],
        )
        out_md = self.path("audit.md")
        res = run(
            CHECK, "audit-export", "--results", exp, "--top", "5",
            "--watch-terms", "TAM",
            "--other-block-terms", "technology acceptance,perceived usefulness,utaut",
            "--out", out_md,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Records read: 3", res.stdout)
        self.assertIn("Book Chapter (1)", res.stdout)
        self.assertIn("German (1)", res.stdout)
        self.assertIn("industry 5.0", res.stdout)
        self.assertIn("TAM: matched 3 of 3 records (sole match without other block terms: 2)", res.stdout)
        self.assertIn("thermal activity", res.stdout)
        self.assertTrue(os.path.isfile(out_md))

    def test_ris_audit_reads_keywords_and_types(self):
        ris = self.write_text("pilot.ris", "\n".join([
            "TY  - JOUR",
            "TI  - Rainwater harvesting adoption in commercial offices",
            "AB  - Facility managers report cost barriers to rainwater harvesting.",
            "KW  - Rainwater harvesting",
            "KW  - Commercial buildings",
            "PY  - 2024",
            "LA  - English",
            "ER  -",
            "",
            "TY  - CONF",
            "TI  - Stormwater capture in retail parks",
            "AB  - Municipal compliance drives stormwater capture adoption.",
            "KW  - Stormwater capture",
            "PY  - 2025",
            "LA  - English",
            "ER  -",
        ]))
        res = run(CHECK, "audit-export", "--results", ris, "--top", "5")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Records read: 2", res.stdout)
        self.assertIn("Year span: 2024–2025", res.stdout)
        self.assertIn("rainwater harvesting", res.stdout)
        self.assertIn("stormwater capture", res.stdout)


class TestSeedCheck(Tmp):
    def test_csv_doi_and_title_matching_plus_near_match_and_miss(self):
        seeds = self.write_csv("seeds.csv", ["id", "title", "doi"], [
            ["S1", "Adoption of rainwater harvesting in Accra offices", "10.1000/abc.1"],
            ["S2", "Roof-water collection in Johannesburg shopping centres", ""],
            ["S3", "Facility managers perceptions of rainwater reuse in Nairobi hotels", ""],
            ["S4", "Stormwater capture in Gaborone retail parks", "10.1000/miss.4"],
        ])
        results = self.write_csv("export.csv", ["EID", "Title", "DOI"], [
            ["E1", "Different punctuation version of S1", "https://doi.org/10.1000/ABC.1"],
            ["E2", "Roof water collection in Johannesburg shopping centres!", ""],
            ["E3", "Facility managers perceptions of rainwater reuse in Nairobi hotel", ""],
        ])
        out_csv = self.path("report.csv")
        r_fail = run(CHECK, "seed-check", "--seeds", seeds, "--results", results, "--out", out_csv)
        self.assertEqual(r_fail.returncode, 1)
        self.assertIn("Seed papers retrieved (exact): 2 of 4", r_fail.stdout)
        self.assertIn("NEAR-MATCH S3", r_fail.stdout)
        self.assertIn("MISSED     S4", r_fail.stdout)

        with open(out_csv, encoding="utf-8") as f:
            rows = {r["seed_id"]: r for r in csv.DictReader(f)}
        self.assertEqual(rows["S1"]["match_type"], "doi")
        self.assertEqual(rows["S2"]["match_type"], "title")
        self.assertEqual(rows["S3"]["status"], "NEAR-MATCH")
        self.assertEqual(rows["S4"]["status"], "MISSED")

        r_allow = run(CHECK, "seed-check", "--seeds", seeds, "--results", results, "--allow-misses")
        self.assertEqual(r_allow.returncode, 0, r_allow.stdout)


class TestLogCheck(Tmp):
    def test_planned_vs_executed_and_syntax_enforcement(self):
        log = self.write_csv(
            "log.csv",
            ["database", "interface_platform", "status", "search_date", "exact_query",
             "limits_filters", "records_retrieved", "seeds_retrieved"],
            [
                ["scopus", "Scopus (Elsevier)", "executed", "2026-12-08",
                 'TITLE-ABS-KEY(("mass timber" OR glulam) AND (adopt* OR barrier*))',
                 "English; 2015-2026", "120", "5/5"],
                ["wos", "Web of Science Core Collection", "planned", "",
                 'TS=(("mass timber" OR glulam) AND (adopt* OR barrier*))',
                 "English; 2015-2026", "", ""],
            ],
        )
        ok = run(CHECK, "log-check", "--log", log)
        self.assertEqual(ok.returncode, 0, ok.stdout)
        self.assertIn("executed: 1, planned: 1", ok.stdout)
        self.assertIn("Total records identified across executed rows: 120", ok.stdout)

        req = run(CHECK, "log-check", "--log", log, "--require-all-executed")
        self.assertEqual(req.returncode, 1)
        self.assertIn("status is still 'planned'", req.stdout)

    def test_executed_row_with_unverified_or_bad_date_fails(self):
        log = self.write_csv(
            "bad.csv",
            ["database", "interface_platform", "status", "search_date", "exact_query",
             "limits_filters", "records_retrieved", "seeds_retrieved"],
            [
                ["pubmed", "PubMed (NLM)", "executed", "08/12/2026",
                 '("Wood"[MeSH Terms] [UNVERIFIED]) AND (adopt*[tiab])',
                 "None", "not-a-number", ""],
            ],
        )
        out = run(CHECK, "log-check", "--log", log)
        self.assertEqual(out.returncode, 1)
        self.assertIn("ISO search_date", out.stdout)
        self.assertIn("non-negative integer", out.stdout)
        self.assertIn("[UNVERIFIED]", out.stdout)

    def test_log_check_rejects_placeholders_in_executed_and_warns_in_planned(self):
        planned_md = self.write_text(
            "planned.md",
            "\n".join([
                "| database | interface_platform | status | search_date | exact_query | limits_filters | records_retrieved | seeds_retrieved |",
                "|---|---|---|---|---|---|---|---|",
                "| scopus | Scopus (Elsevier) | planned | | See below | None | | |",
                "| wos | Web of Science Core Collection | planned | | `see §5, WoS v2` | None | | |",
                "| pubmed | PubMed (NLM) | planned | | TBD | None | | |",
                "| proquest | ProQuest | planned | | [paste exact planned string] | None | | |",
            ]),
        )
        p_out = run(CHECK, "log-check", "--log", planned_md)
        self.assertEqual(p_out.returncode, 0, p_out.stdout)
        self.assertIn("Result: PASS", p_out.stdout)
        self.assertIn("cross-reference pointer ('See below')", p_out.stdout)
        self.assertIn("cross-reference pointer ('see §5, WoS v2')", p_out.stdout)
        self.assertIn("placeholder value ('TBD')", p_out.stdout)
        self.assertIn("template bracket placeholder ('[paste exact planned string]')", p_out.stdout)

        bad_exec_values = [
            "See below",
            "see §5, Scopus v2",
            "See Section 5",
            "TBD",
            "N/A",
            "[exact copy-pasteable string]",
            "queries_v2.csv",
        ]
        for val in bad_exec_values:
            with self.subTest(exact_query=val):
                bad_csv = self.write_csv(
                    "exec_bad.csv",
                    ["database", "interface_platform", "status", "search_date", "exact_query",
                     "limits_filters", "records_retrieved", "seeds_retrieved"],
                    [["scopus", "Scopus (Elsevier)", "executed", "2026-12-08", val, "None", "42", "5/5"]],
                )
                e_out = run(CHECK, "log-check", "--log", bad_csv)
                self.assertEqual(e_out.returncode, 1, f"expected FAIL for {val!r}: {e_out.stdout}")
                self.assertIn("Result: FAIL", e_out.stdout)

    def test_log_check_accepts_legitimate_plain_single_term_executed_queries(self):
        good_plain = self.write_csv(
            "exec_plain.csv",
            ["database", "interface_platform", "status", "search_date", "exact_query",
             "limits_filters", "records_retrieved", "seeds_retrieved"],
            [
                ["scopus", "Scopus (Elsevier)", "executed", "2026-12-08", "bibliometrics", "None", "15", "n/a"],
                ["wos", "Web of Science Core Collection", "executed", "2026-12-08", '"mass timber"', "None", "31", "n/a"],
                ["pubmed", "PubMed (NLM)", "executed", "2026-12-08", "diabetes mellitus", "None", "120", "n/a"],
                ["generic", "Generic", "executed", "2026-12-08", "ergonomics", "None", "8", "n/a"],
            ],
        )
        out = run(CHECK, "log-check", "--log", good_plain, "--require-all-executed")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("Result: PASS", out.stdout)
        self.assertIn("Total records identified across executed rows: 174", out.stdout)


class TestSyntheticSearchExample(unittest.TestCase):
    def test_valid_batch_passes_and_flawed_batch_fails(self):
        v = run(CHECK, "syntax", "--batch", os.path.join(EXAMPLE, "queries-valid.csv"))
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)
        self.assertEqual(v.stdout.count("Result: PASS"), 8)

        f = run(CHECK, "syntax", "--batch", os.path.join(EXAMPLE, "queries-flawed.csv"))
        self.assertEqual(f.returncode, 1)
        self.assertEqual(f.stdout.count("Result: FAIL"), 4)

    def test_seed_check_v1_misses_s04_and_v2_ris_passes(self):
        s1 = run(CHECK, "seed-check",
                 "--seeds", os.path.join(EXAMPLE, "seeds.csv"),
                 "--results", os.path.join(EXAMPLE, "scopus-test-export_v1.csv"))
        self.assertEqual(s1.returncode, 1)
        self.assertIn("Seed papers retrieved (exact): 4 of 5", s1.stdout)
        self.assertIn("MISSED     S04", s1.stdout)

        s2 = run(CHECK, "seed-check",
                 "--seeds", os.path.join(EXAMPLE, "seeds.csv"),
                 "--results", os.path.join(EXAMPLE, "scopus-test-export_v2.ris"))
        self.assertEqual(s2.returncode, 0, s2.stdout)
        self.assertIn("Seed papers retrieved (exact): 5 of 5", s2.stdout)
        self.assertIn("Result: PASS", s2.stdout)

    def test_example_prisma_s_logs_pass_in_csv_and_md(self):
        for fname in ("search-log_v1.csv", "search-log_v1.md"):
            with self.subTest(fname=fname):
                out = run(CHECK, "log-check",
                          "--log", os.path.join(EXAMPLE, fname),
                          "--require-all-executed")
                self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
                self.assertIn("Total records identified across executed rows: 343", out.stdout)
                self.assertIn("Result: PASS", out.stdout)


if __name__ == "__main__":
    unittest.main()
