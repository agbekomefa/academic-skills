"""Tests for the full-text-screening script. Standard library only.

Run from the repository root:  python -m unittest discover -s tests -v
"""
import csv
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULLTEXT = os.path.join(ROOT, "skills", "full-text-screening", "scripts", "fulltext.py")
EXAMPLE = os.path.join(ROOT, "examples", "synthetic-full-text")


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

    def write_csv(self, name, header, rows):
        p = self.path(name)
        with open(p, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(rows)
        return p

    def write_pages(self, rec_id, page_texts):
        pages_dir = self.path("pages")
        os.makedirs(pages_dir, exist_ok=True)
        p = os.path.join(pages_dir, f"{rec_id}.txt")
        with open(p, "w", encoding="utf-8") as f:
            for n, txt in enumerate(page_texts, 1):
                f.write(f"===== PDF PAGE {n} =====\n{txt}\n\n")
        return pages_dir


HEAD = ["id", "decision", "exclusion_reason", "answer_to_question", "evidence", "confidence"]


class TestCheckPdfs(Tmp):
    def test_valid_pages_pass(self):
        pdir = self.write_pages("P1", [
            "Adoption of Solar Heating in Commercial Hotels. " + "word " * 40,
            "Methods and findings from twelve commercial hotels surveyed in 2024.",
        ])
        mp = self.write_csv("map.csv", ["id", "file", "title"], [
            ["P1", "P1.pdf", "Adoption of Solar Heating in Commercial Hotels"],
        ])
        out = run(FULLTEXT, "check-pdfs", "--pages-dir", pdir, "--map", mp)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("PASS", out.stdout)

    def test_title_mismatch_and_zero_text_fail(self):
        pdir = self.write_pages("P1", ["Unrelated Chemistry Article about Polymers. " + "word " * 40])
        self.write_pages("P2", ["Only five words here."])
        mp = self.write_csv("map.csv", ["id", "file", "title"], [
            ["P1", "P1.pdf", "Rainwater Harvesting in Accra Offices"],
            ["P2", "P2.pdf", "Scanned Paper"],
        ])
        out = run(FULLTEXT, "check-pdfs", "--pages-dir", pdir, "--map", mp)
        self.assertEqual(out.returncode, 1)
        self.assertIn("title not matched", out.stdout)
        self.assertIn("likely scanned PDF", out.stdout)

    def test_preprint_warns_without_failing(self):
        pdir = self.write_pages("P1", [
            "Author Accepted Manuscript (preprint) on Commercial Solar Adoption. " + "word " * 40
        ])
        mp = self.write_csv("map.csv", ["id", "file", "title"], [
            ["P1", "P1.pdf", "Commercial Solar Adoption"],
        ])
        out = run(FULLTEXT, "check-pdfs", "--pages-dir", pdir, "--map", mp)
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn("WARN P1: possible preprint", out.stdout)
        self.assertIn("PASS", out.stdout)


class TestValidateFulltext(Tmp):
    def test_single_and_cross_page_quotations_pass(self):
        pdir = self.write_pages("P1", [
            "Introduction paragraph here. Thirty-four managers reported that upfront capital costs",
            "Header Line 2024\ndelayed approval by their investment committees during the dry season.",
        ])
        scr = self.write_csv("r1.csv", HEAD, [[
            "P1", "INCLUDE", "", "Meets all criteria.",
            '"Thirty-four managers reported that upfront capital costs delayed approval by their investment committees" (pp. 1-2)',
            "high",
        ]])
        out = run(FULLTEXT, "validate-fulltext", "--screen", scr, "--ids", "P1", "--pages-dir", pdir)
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn("quotations on their cited page: 1 of 1", out.stdout)
        self.assertIn("PASS", out.stdout)

    def test_wrong_page_ellipsis_and_missing_reason_fail(self):
        pdir = self.write_pages("P1", [
            "Page one states that only residential households were sampled in this survey.",
            "Page two reports conclusions for residential homeowners across the district.",
        ])
        scr = self.write_csv("r1.csv", HEAD, [[
            "P1", "EXCLUDE", "", "Residential only.",
            '"only residential households were sampled in this survey" (p. 2) | "Page two ... homeowners" (p. 2)',
            "high",
        ]])
        out = run(FULLTEXT, "validate-fulltext", "--screen", scr, "--ids", "P1", "--pages-dir", pdir)
        self.assertEqual(out.returncode, 1)
        self.assertIn("exclusion_reason must be given exactly when EXCLUDE", out.stdout)
        self.assertIn("not the cited page 2", out.stdout)
        self.assertIn("contains an ellipsis", out.stdout)

    def test_non_adjacent_page_range_and_unknown_reason_fail(self):
        pdir = self.write_pages("P1", ["Alpha beta gamma delta epsilon.", "Zeta eta theta.", "Iota kappa lambda."])
        scr = self.write_csv("r1.csv", HEAD, [[
            "P1", "EXCLUDE", "BOGUS", "Out of scope.",
            '"Alpha beta gamma delta epsilon." (pp. 1-3)',
            "low",
        ]])
        out = run(FULLTEXT, "validate-fulltext", "--screen", scr, "--ids", "P1",
                  "--pages-dir", pdir, "--reasons", "SETTING,OUTCOME")
        self.assertEqual(out.returncode, 1)
        self.assertIn("unknown exclusion_reason 'BOGUS'", out.stdout)
        self.assertIn("two adjacent pages only", out.stdout)


class TestReconcileAndSummary(Tmp):
    def test_reconcile_tiers_kappa_and_reason_mismatch(self):
        r1 = self.write_csv("r1.csv", HEAD, [
            ["A1", "INCLUDE", "", "yes", '"quote one here" (p. 1)', "high"],
            ["A2", "EXCLUDE", "SETTING", "no", '"quote two here" (p. 1)', "high"],
            ["A3", "EXCLUDE", "OUTCOME", "no", '"quote three here" (p. 1)', "medium"],
            ["A4", "UNSURE", "", "maybe", '"quote four here" (p. 1)', "low"],
        ])
        r2 = self.write_csv("r2.csv", HEAD, [
            ["A1", "INCLUDE", "", "yes", '"quote one here" (p. 1)', "high"],
            ["A2", "EXCLUDE", "OUTCOME", "no", '"quote two here" (p. 1)', "high"],
            ["A3", "INCLUDE", "", "yes", '"quote three here" (p. 1)', "medium"],
            ["A4", "UNSURE", "", "maybe", '"quote four here" (p. 1)', "low"],
        ])
        out_csv = self.path("rec1.csv")
        out = run(FULLTEXT, "reconcile", "--r1", r1, "--r2", r2, "--out", out_csv)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("disagreement: 1", out.stdout)
        self.assertIn("unsure: 1", out.stdout)
        self.assertIn("agreed-include: 1", out.stdout)
        self.assertIn("agreed-exclude: 1", out.stdout)
        self.assertIn("A2 (SETTING vs OUTCOME)", out.stdout)
        with open(out_csv, encoding="utf-8") as f:
            rows = {r["id"]: r for r in csv.DictReader(f)}
        self.assertEqual(rows["A2"]["reason_match"], "no")
        self.assertEqual(rows["A3"]["review_tier"], "disagreement")

    def test_summary_verifies_prisma_and_shared_evidence(self):
        rec = self.write_csv(
            "rec2.csv",
            ["id", "researcher_decision", "researcher_reason", "shared_evidence_group"],
            [
                ["A1", "INCLUDE", "", "S1"],
                ["A2", "INCLUDE", "", "S1"],
                ["A3", "INCLUDE", "", ""],
                ["A4", "EXCLUDE", "SETTING", ""],
            ],
        )
        out = run(FULLTEXT, "summary", "--reconciliation", rec, "--reasons", "SETTING,OUTCOME",
                  "--sought", "5", "--not-retrieved", "1")
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn("Reports assessed for eligibility: 4", out.stdout)
        self.assertIn("Reports excluded at full text: 1", out.stdout)
        self.assertIn("Reports of included studies: 3", out.stdout)
        self.assertIn("Studies included in review (grouping shared evidence): 2", out.stdout)
        self.assertIn("PASS", out.stdout)

    def test_summary_rejects_pending_and_bad_arithmetic(self):
        rec = self.write_csv(
            "rec2.csv",
            ["id", "researcher_decision", "researcher_reason", "shared_evidence_group"],
            [
                ["A1", "", "", ""],
                ["A2", "EXCLUDE", "", ""],
            ],
        )
        out = run(FULLTEXT, "summary", "--reconciliation", rec, "--sought", "5", "--not-retrieved", "1")
        self.assertEqual(out.returncode, 1)
        self.assertIn("researcher_decision is blank", out.stdout)
        self.assertIn("EXCLUDE without researcher_reason", out.stdout)
        self.assertIn("retrieval arithmetic mismatch", out.stdout)


class TestSyntheticFullTextExample(unittest.TestCase):
    IDS = "FT01,FT02,FT03,FT04,FT05,FT06"
    REASONS = "DOC,LANG,DATE,SETTING,SCOPE,OUTCOME,EVIDENCE"

    def test_example_pages_check_and_validate(self):
        out = run(FULLTEXT, "check-pdfs",
                  "--pages-dir", os.path.join(EXAMPLE, "pages"),
                  "--map", os.path.join(EXAMPLE, "pdf-map.csv"))
        self.assertEqual(out.returncode, 0, out.stdout)
        for name in ("reviewer1.csv", "reviewer2.csv"):
            v = run(FULLTEXT, "validate-fulltext",
                    "--screen", os.path.join(EXAMPLE, name),
                    "--ids", self.IDS,
                    "--pages-dir", os.path.join(EXAMPLE, "pages"),
                    "--reasons", self.REASONS)
            self.assertEqual(v.returncode, 0, v.stdout)

    def test_example_summary_passes(self):
        s = run(FULLTEXT, "summary",
                "--reconciliation", os.path.join(EXAMPLE, "reconciliation_v2.csv"),
                "--reasons", self.REASONS,
                "--sought", "7", "--not-retrieved", "1")
        self.assertEqual(s.returncode, 0, s.stdout)
        self.assertIn("Studies included in review (grouping shared evidence): 2", s.stdout)

    @unittest.skipUnless(shutil.which("pdftotext"), "pdftotext (Poppler) not installed")
    def test_example_real_pdfs_validate(self):
        c = run(FULLTEXT, "check-pdfs",
                "--pdf-dir", os.path.join(EXAMPLE, "pdfs"),
                "--map", os.path.join(EXAMPLE, "pdf-map.csv"))
        self.assertEqual(c.returncode, 0, c.stdout)
        v = run(FULLTEXT, "validate-fulltext",
                "--screen", os.path.join(EXAMPLE, "reviewer1.csv"),
                "--ids", self.IDS,
                "--pdf-dir", os.path.join(EXAMPLE, "pdfs"),
                "--map", os.path.join(EXAMPLE, "pdf-map.csv"),
                "--reasons", self.REASONS)
        self.assertEqual(v.returncode, 0, v.stdout)


if __name__ == "__main__":
    unittest.main()
