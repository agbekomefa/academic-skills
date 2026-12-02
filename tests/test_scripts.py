"""Tests for the title-abstract-screening scripts. Standard library only.

Run from the repository root:  python -m unittest discover -s tests -v
"""
import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "title-abstract-screening", "scripts")
SCREEN = os.path.join(SCRIPTS, "screen.py")
DEDUPE = os.path.join(SCRIPTS, "dedupe.py")
EXAMPLE = os.path.join(ROOT, "examples", "synthetic-review")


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

    def write_records(self, recs):
        p = self.path("records.jsonl")
        with open(p, "w", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r) + "\n")
        return p

    def write_csv(self, name, header, rows):
        p = self.path(name)
        with open(p, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(rows)
        return p


RECS = [{"id": f"R{i:02d}", "title": f"Title {i}", "abstract": f"Abstract number {i} ends with these six words here"}
        for i in range(1, 13)]
END = "ends with these six words here"
HEAD = ["id", "code", "reason_code", "note", "abstract_end"]


class TestValidate(Tmp):
    def test_good_screen_passes(self):
        recs = self.write_records(RECS)
        scr = self.write_csv("r1.csv", HEAD, [[r["id"], "EX", "SETTING", "n", END] for r in RECS])
        out = run(SCREEN, "validate", "--records", recs, "--screen", scr, "--reasons", "SETTING")
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn("PASS", out.stdout)

    def test_missing_record_and_wrong_ending_fail(self):
        recs = self.write_records(RECS)
        rows = [[r["id"], "ADV", "", "n", END] for r in RECS[:-1]]
        rows[0][4] = "a different ending entirely here"
        scr = self.write_csv("r1.csv", HEAD, rows)
        out = run(SCREEN, "validate", "--records", recs, "--screen", scr)
        self.assertEqual(out.returncode, 1)
        self.assertIn("not screened", out.stdout)
        self.assertIn("abstract_end mismatch", out.stdout)

    def test_reason_rules(self):
        recs = self.write_records(RECS[:2])
        scr = self.write_csv("r1.csv", HEAD, [["R01", "EX", "", "n", END], ["R02", "ADV", "SETTING", "n", END]])
        out = run(SCREEN, "validate", "--records", recs, "--screen", scr)
        self.assertEqual(out.returncode, 1)
        self.assertIn("EX without reason_code", out.stdout)
        self.assertIn("reason_code given for ADV", out.stdout)

    def test_missing_abstract_end_column_fails(self):
        recs = self.write_records(RECS[:1])
        scr = self.write_csv("r1.csv", ["id", "code", "reason_code", "note"], [["R01", "ADV", "", "n"]])
        out = run(SCREEN, "validate", "--records", recs, "--screen", scr)
        self.assertEqual(out.returncode, 1)
        self.assertIn("missing required abstract_end", out.stdout)


class TestReconcile(Tmp):
    def reconcile(self, c1, c2, extra=()):
        recs = self.write_records(RECS)
        r1 = self.write_csv("r1.csv", HEAD, [[r["id"], c, "SETTING" if c == "EX" else "", "n", END] for r, c in zip(RECS, c1)])
        r2 = self.write_csv("r2.csv", HEAD, [[r["id"], c, "SETTING" if c == "EX" else "", "n", END] for r, c in zip(RECS, c2)])
        out_csv = self.path("rec.csv")
        out = run(SCREEN, "reconcile", "--records", recs, "--r1", r1, "--r2", r2, "--seed", "7", "--out", out_csv, *extra)
        rows = []
        if out.returncode == 0:
            with open(out_csv, encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
        return out, {r["id"]: r for r in rows}

    def test_tiers(self):
        c1 = ["ADV", "UNC", "ADV", "EX", "REV", "EX"] + ["EX"] * 6
        c2 = ["ADV", "UNC", "EX", "REV", "REV", "EX"] + ["EX"] * 6
        out, rows = self.reconcile(c1, c2)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(rows["R01"]["review_tier"], "corpus")
        self.assertEqual(rows["R02"]["corpus_type"], "both UNC")
        self.assertEqual(rows["R03"]["corpus_type"], "split")
        self.assertEqual(rows["R04"]["review_tier"], "disagreement")
        self.assertEqual(rows["R05"]["review_tier"], "context-excluded")

    def test_check_floor_takes_all_when_fewer_than_ten(self):
        out, rows = self.reconcile(["ADV"] * 4 + ["EX"] * 8, ["ADV"] * 4 + ["EX"] * 8)
        self.assertEqual(sum(r["review_tier"] == "check" for r in rows.values()), 8)
        self.assertEqual(sum(r["review_tier"] == "auto" for r in rows.values()), 0)

    def test_sample_is_reproducible(self):
        _, a = self.reconcile(["EX"] * 12, ["EX"] * 12, ("--min-check", "3", "--sample-frac", "0.25"))
        _, b = self.reconcile(["EX"] * 12, ["EX"] * 12, ("--min-check", "3", "--sample-frac", "0.25"))
        pick = lambda rows: sorted(i for i, r in rows.items() if r["review_tier"] == "check")
        self.assertEqual(len(pick(a)), 3)
        self.assertEqual(pick(a), pick(b))

    def test_locked_rulings_carried_and_outside_sample(self):
        locked = self.write_csv("locked.csv", ["id", "decision", "reason", "note"], [["R12", "EX", "SETTING", "ruling"]])
        out, rows = self.reconcile(["EX"] * 12, ["EX"] * 12, ("--locked", locked))
        self.assertIn("excluding 1 locked", out.stdout)
        self.assertEqual(rows["R12"]["review_tier"], "locked")
        self.assertEqual(rows["R12"]["researcher_decision"], "EX")
        self.assertEqual(rows["R12"]["title_abstract_outcome"], "excluded")
        self.assertEqual(sum(r["review_tier"] == "check" for r in rows.values()), 10)

    def test_repeated_ids_rejected(self):
        recs = self.write_records(RECS[:1])
        r = self.write_csv("r.csv", HEAD, [["R01", "ADV", "", "n", END], ["R01", "ADV", "", "n", END]])
        out = run(SCREEN, "reconcile", "--records", recs, "--r1", r, "--r2", r, "--seed", "1", "--out", self.path("o.csv"))
        self.assertNotEqual(out.returncode, 0)


class TestOverrides(Tmp):
    def rec(self, rows):
        head = ["id", "r1_code", "r2_code", "review_tier", "researcher_decision", "researcher_reason", "researcher_note"]
        return self.write_csv("rec.csv", head, rows)

    def test_pause_on_repeated_exclusion_of_agreed_advances(self):
        rows = [[f"R{i}", "ADV", "ADV", "corpus", "EX", "technical test only", ""] for i in range(3)]
        out = run(SCREEN, "overrides", "--reconciliation", self.rec(rows))
        self.assertIn("PAUSE", out.stdout)
        self.assertIn("3 x technical test only", out.stdout)

    def test_unc_exclusions_do_not_pause(self):
        rows = [[f"R{i}", "UNC", "ADV", "corpus", "EX", "", ""] for i in range(5)]
        out = run(SCREEN, "overrides", "--reconciliation", self.rec(rows))
        self.assertIn("no pattern threshold reached", out.stdout)

    def test_single_overturned_sampled_exclusion_pauses(self):
        rows = [["R1", "EX", "EX", "check", "ADV", "", ""]]
        out = run(SCREEN, "overrides", "--reconciliation", self.rec(rows))
        self.assertIn("PAUSE", out.stdout)

    def test_agreed_context_records_are_not_exclusions(self):
        rows = [["R1", "REV", "REV", "context", "ADV", "", ""]]
        out = run(SCREEN, "overrides", "--reconciliation", self.rec(rows))
        self.assertIn("no pattern threshold reached", out.stdout)


class TestDedupe(Tmp):
    def test_doi_and_title_matches(self):
        recs = [{"id": "A", "title": "Solar water heating in hotels", "doi": "10.1/X"},
                {"id": "B", "title": "Solar Water-Heating in Hotels", "doi": "https://doi.org/10.1/x"},
                {"id": "C", "title": "Something else entirely", "doi": ""},
                {"id": "D", "title": "something ELSE entirely!", "doi": ""}]
        p = self.write_records(recs)
        out_csv = self.path("d.csv")
        out = run(DEDUPE, p, "--out", out_csv)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("duplicate groups: 2", out.stdout)

    def test_export_headers_accepted(self):
        p = self.write_csv("export.csv", ["ID", "Authors", "Year", "Source title", "Title"],
                           [["S1", "Quist Q.", "2020", "J X", "Solar water heating in small hotels"],
                            ["S2", "Other O.", "2021", "J Y", "Solar Water Heating in Small Hotels!"]])
        out_csv = self.path("d.csv")
        out = run(DEDUPE, p, "--out", out_csv)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("duplicate groups: 1", out.stdout)
        with open(out_csv, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(rows[0]["first_author"], "Quist Q.")
        self.assertEqual(rows[0]["source"], "J X")

    def test_missing_title_column_named(self):
        p = self.write_csv("bad.csv", ["ID", "Heading"], [["S1", "x"]])
        out = run(DEDUPE, p, "--out", self.path("d.csv"))
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("need an id and a title column", out.stderr)


class TestExample(unittest.TestCase):
    def test_example_reviewer_outputs_validate(self):
        for n in (1, 2):
            out = run(SCREEN, "validate", "--records", os.path.join(EXAMPLE, "records.jsonl"),
                      "--screen", os.path.join(EXAMPLE, f"reviewer{n}.csv"),
                      "--reasons", "DOC,LANG,SETTING,OUTCOME,EVIDENCE")
            self.assertEqual(out.returncode, 0, out.stdout)


if __name__ == "__main__":
    unittest.main()
