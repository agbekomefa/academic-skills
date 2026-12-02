#!/usr/bin/env python3
"""Check reviewer screens, reconcile two title-and-abstract screens, route records
and find patterns in the researcher's overrides. Standard library only: runs in
any Python 3.10+ environment, including a chat's code tool.

Subcommands
  validate   check one screen against the records file
  reconcile  merge two screens, report agreement and assign review tiers
  overrides  after (partial) adjudication, find where the researcher reverses
             both reviewers, so a criteria problem is caught early

Records file (JSONL): id, title, abstract; optional first_author or authors,
year, type, source.
Screen CSV: id,code,reason_code,note,abstract_end
Locked rulings CSV: id,decision[,reason,note]

Examples
  python3 -I screen.py validate --records recs.jsonl --screen r1.csv \\
      --reasons DOC,LANG,SETTING,OUTCOME,EVIDENCE
  python3 -I screen.py reconcile --records recs.jsonl --r1 r1.csv --r2 r2.csv \\
      --seed 20261114 --out reconciliation_v1.csv [--locked rulings.csv] [--context-kept]
  python3 -I screen.py overrides --reconciliation reconciliation_v2-interim.csv
"""
import argparse
import csv
import json
import math
import random
import re
import sys
import unicodedata

CODES = ["ADV", "UNC", "REV", "CON", "EX"]
ADVANCE = {"ADV", "UNC"}
CONTEXT = {"REV", "CON"}


def load_records(path):
    with open(path, encoding="utf-8") as f:
        return {str(r["id"]): r for r in (json.loads(l) for l in f if l.strip())}


def load_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def id_key(x):
    return (0, int(x), x) if x.isdigit() else (1, x)


def words(text):
    t = unicodedata.normalize("NFKD", text or "")
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.findall(r"[a-z0-9]+", t)


def fk(k):
    return "undefined (every record in one class)" if k != k else f"{k:.2f}"


def kappa(pairs):
    """Cohen's kappa for a list of (a, b) labels."""
    n = len(pairs)
    if n == 0:
        return float("nan"), float("nan")
    po = sum(a == b for a, b in pairs) / n
    labels = {x for p in pairs for x in p}
    pe = sum((sum(a == l for a, _ in pairs) / n) * (sum(b == l for _, b in pairs) / n) for l in labels)
    return po, (po - pe) / (1 - pe) if pe < 1 else float("nan")


# ---------------------------------------------------------------- validate

def check_screen(recs, rows, reasons):
    problems = []
    seen = {}
    for k, r in enumerate(rows, 2):
        i = str(r.get("id", "")).strip()
        code = (r.get("code") or "").strip()
        reason = (r.get("reason_code") or "").strip()
        if i in seen:
            problems.append(f"line {k}: id {i} repeated (first at line {seen[i]})")
        seen[i] = k
        if i not in recs:
            problems.append(f"line {k}: id {i} not in records file")
        if code not in CODES:
            problems.append(f"line {k}: id {i} invalid code {code!r}")
        if code == "EX" and not reason:
            problems.append(f"line {k}: id {i} EX without reason_code")
        if code != "EX" and reason:
            problems.append(f"line {k}: id {i} reason_code given for {code}")
        if code == "EX" and reasons and reason not in reasons:
            problems.append(f"line {k}: id {i} unknown reason_code {reason!r}")
    missing = sorted(set(recs) - set(seen), key=lambda x: (len(x), x))
    if missing:
        problems.append(f"{len(missing)} record(s) not screened: {', '.join(missing[:30])}"
                        + (" …" if len(missing) > 30 else ""))

    end_note = "abstract_end column absent: whole-abstract reading not checked"
    if rows and "abstract_end" not in rows[0]:
        problems.append("missing required abstract_end column")
    if rows and "abstract_end" in rows[0]:
        bad = []
        for r in rows:
            i = str(r.get("id", "")).strip()
            if i not in recs:
                continue
            truth = words(recs[i].get("abstract"))
            given = words(r.get("abstract_end"))
            if not truth and not given:
                continue
            # accept if the reviewer's words are the true ending; at least four words
            # (or the whole abstract if shorter) so a stray final word cannot pass
            ok = bool(given) and len(given) >= min(4, len(truth)) and truth[-len(given):] == given
            if not ok:
                bad.append(i)
        end_note = (f"abstract_end: {len(rows) - len(bad)} of {len(rows)} match the true ending"
                    + (f"; mismatches: {', '.join(bad[:30])}" + (" …" if len(bad) > 30 else "") if bad else ""))
        if bad:
            problems.append(f"{len(bad)} abstract_end mismatch(es)")
    return problems, end_note


def cmd_validate(a):
    recs = load_records(a.records)
    rows = load_csv(a.screen)
    reasons = {x.strip() for x in a.reasons.split(",") if x.strip()} if a.reasons else set()
    problems, end_note = check_screen(recs, rows, reasons)
    counts, rcounts = {}, {}
    for r in rows:
        c = (r.get("code") or "").strip()
        counts[c] = counts.get(c, 0) + 1
        if c == "EX":
            x = (r.get("reason_code") or "").strip()
            rcounts[x] = rcounts.get(x, 0) + 1
    print(f"rows: {len(rows)}; records: {len(recs)}")
    print("codes: " + ", ".join(f"{c} {counts.get(c, 0)}" for c in CODES))
    print("EX reasons: " + ", ".join(f"{k} {v}" for k, v in sorted(rcounts.items(), key=lambda x: -x[1])))
    print(end_note)
    if problems:
        print("FAIL")
        for p in problems:
            print("  " + p)
        sys.exit(1)
    print("PASS")


# ---------------------------------------------------------------- reconcile

def tier(c1, c2, context_kept):
    if c1 in ADVANCE or c2 in ADVANCE:
        return "corpus"
    if c1 != c2:
        return "disagreement"
    if c1 in CONTEXT:
        return "context" if context_kept else "context-excluded"
    return "agreed-ex"


def outcome(decision):
    return {"ADV": "full text", "UNC": "full text", "EX": "excluded",
            "REV": "context", "CON": "context"}.get(decision, "")


def cmd_reconcile(a):
    if not 0 <= a.sample_frac <= 1:
        sys.exit("error: sample fraction must be between zero and one")
    if a.min_check < 0:
        sys.exit("error: --min-check cannot be negative")
    recs = load_records(a.records)
    rows1, rows2 = load_csv(a.r1), load_csv(a.r2)
    s1 = {str(r["id"]).strip(): r for r in rows1}
    s2 = {str(r["id"]).strip(): r for r in rows2}
    for name, rows_, s in (("r1", rows1, s1), ("r2", rows2, s2)):
        if len(rows_) != len(s):
            sys.exit(f"error: {name} has repeated IDs; run validate first")
    for name, s in (("r1", s1), ("r2", s2)):
        if set(s) != set(recs):
            sys.exit(f"error: {name} IDs do not match the records file; run validate first")

    locked = {}
    if a.locked:
        for r in load_csv(a.locked):
            i = str(r["id"]).strip()
            d = (r.get("decision") or "").strip()
            allowed = ("ADV", "UNC", "EX") + (("REV", "CON") if a.context_kept else ())
            if i not in recs:
                sys.exit(f"error: locked ruling {i} is not in the records file")
            if i in locked:
                sys.exit(f"error: locked ruling {i} appears twice")
            if d not in allowed:
                sys.exit(f"error: locked ruling {i} has decision {d!r}; use {', '.join(allowed)}")
            locked[i] = r

    ids = sorted(recs, key=id_key)
    rows = []
    for i in ids:
        c1, c2 = s1[i]["code"].strip(), s2[i]["code"].strip()
        t = "locked" if i in locked else tier(c1, c2, a.context_kept)
        rows.append({"id": i, "c1": c1, "c2": c2, "tier": t})

    # the check sample is drawn from agreed exclusions the researcher has not already ruled on
    agreed_ex = sorted((r["id"] for r in rows if r["tier"] == "agreed-ex"), key=id_key)
    n_ex = len(agreed_ex)
    k = min(n_ex, max(math.ceil(a.sample_frac * n_ex), a.min_check))
    random.seed(a.seed)
    sample = set(random.sample(agreed_ex, k)) if agreed_ex else set()
    for r in rows:
        if r["tier"] == "agreed-ex":
            r["tier"] = "check" if r["id"] in sample else "auto"

    binary = [(r["c1"] in ADVANCE, r["c2"] in ADVANCE) for r in rows]
    po_b, k_b = kappa(binary)
    po_f, k_f = kappa([(r["c1"], r["c2"]) for r in rows])

    def sub(r):
        c1, c2 = r["c1"], r["c2"]
        if r["tier"] != "corpus":
            return ""
        if c1 == c2 == "ADV":
            return "both ADV"
        if c1 == c2 == "UNC":
            return "both UNC"
        return "split"

    fields = ["id", "first_author", "year", "type", "title", "source", "doi",
              "r1_code", "r1_reason", "r1_note", "r2_code", "r2_reason", "r2_note",
              "review_tier", "corpus_type",
              "researcher_decision", "researcher_reason", "researcher_note", "title_abstract_outcome"]
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            rec, x1, x2 = recs[r["id"]], s1[r["id"]], s2[r["id"]]
            auto = r["tier"] in ("auto", "context-excluded")
            lk = locked.get(r["id"], {})
            d = (lk.get("decision") or "").strip()
            w.writerow({
                "id": r["id"], "first_author": rec.get("first_author") or rec.get("authors", ""), "year": rec.get("year", ""),
                "type": rec.get("type", ""), "title": rec.get("title", ""), "source": rec.get("source", ""), "doi": rec.get("doi", ""),
                "r1_code": x1["code"].strip(), "r1_reason": (x1.get("reason_code") or "").strip(), "r1_note": x1.get("note", ""),
                "r2_code": x2["code"].strip(), "r2_reason": (x2.get("reason_code") or "").strip(), "r2_note": x2.get("note", ""),
                "review_tier": r["tier"], "corpus_type": sub(r),
                "researcher_decision": d,
                "researcher_reason": (lk.get("reason") or "").strip(),
                "researcher_note": (lk.get("note") or "").strip(),
                "title_abstract_outcome": "excluded" if auto else outcome(d),
            })

    tc = {}
    for r in rows:
        key = r["tier"] + (f" ({sub(r)})" if r["tier"] == "corpus" else "")
        tc[key] = tc.get(key, 0) + 1
    n = len(rows)
    print(f"records: {n}; identical codes: {sum(r['c1'] == r['c2'] for r in rows)}")
    print(f"advance-or-uncertain vs rest: raw agreement {po_b:.1%}, Cohen's kappa {fk(k_b)}")
    print(f"all five codes: raw agreement {po_f:.1%}, Cohen's kappa {fk(k_f)}")
    if locked:
        free = [r for r in rows if r["tier"] != "locked"]
        po_l, k_l = kappa([(r["c1"] in ADVANCE, r["c2"] in ADVANCE) for r in free])
        print(f"excluding {len(locked)} locked calibration records ({len(free)} left): "
              f"raw agreement {po_l:.1%}, Cohen's kappa {fk(k_l)} (calibration records shaped the criteria)")
    if n_ex:
        print(f"agreed exclusions (not locked): {n_ex}; sampled for check: {k} ({k / n_ex:.1%}); "
              f"rule: max(ceil({a.sample_frac:g} x {n_ex}), {a.min_check}), capped at {n_ex}; seed {a.seed}")
    else:
        print("agreed exclusions: 0")
    if locked:
        print(f"locked researcher rulings carried forward: {len(locked)}")
    for key in sorted(tc):
        print(f"  {key}: {tc[key]}")
    print("check sample IDs: " + ", ".join(sorted(sample, key=id_key)))
    print(f"written: {a.out}")


# ---------------------------------------------------------------- overrides

def cmd_overrides(a):
    rows = load_csv(a.reconciliation)
    # pause signal: records both reviewers coded ADV, or both coded EX, that the researcher reverses.
    # Records involving UNC are reported separately: the reviewers already flagged doubt there.
    groups = {"agreed advance overruled": [], "agreed exclusion overruled": [], "unc excluded": []}
    decided_adv = decided_ex = decided_unc = 0
    for r in rows:
        d = (r.get("researcher_decision") or "").strip()
        if not d or r.get("review_tier") == "locked":
            continue
        c1, c2 = (r.get("r1_code") or "").strip(), (r.get("r2_code") or "").strip()
        why = (r.get("researcher_reason") or "").strip() or (r.get("researcher_note") or "").strip() or "(no reason given)"
        if c1 == c2 == "ADV":
            decided_adv += 1
            if d == "EX":
                groups["agreed advance overruled"].append((r["id"], why))
        elif c1 == c2 == "EX":
            decided_ex += 1
            if d in ADVANCE:
                groups["agreed exclusion overruled"].append((r["id"], why))
        elif c1 in ADVANCE and c2 in ADVANCE:
            decided_unc += 1
            if d == "EX":
                groups["unc excluded"].append((r["id"], why))
    oa, oe = len(groups["agreed advance overruled"]), len(groups["agreed exclusion overruled"])
    ou = len(groups["unc excluded"])
    print(f"both reviewers ADV, decided: {decided_adv}; excluded by researcher: {oa}"
          + (f" ({oa / decided_adv:.0%})" if decided_adv else ""))
    print(f"both reviewers EX, decided: {decided_ex}; advanced by researcher: {oe}")
    print(f"both advance-or-uncertain with at least one UNC, decided: {decided_unc}; excluded: {ou} (reported, not a pause signal)")
    for g in ("agreed advance overruled", "agreed exclusion overruled", "unc excluded"):
        if groups[g]:
            print(f"\n{g}, grouped by the researcher's reason:")
            by = {}
            for i, why in groups[g]:
                by.setdefault(why, []).append(i)
            for why, ids in sorted(by.items(), key=lambda x: -len(x[1])):
                print(f"  {len(ids)} x {why}: {', '.join(ids)}")
    rate = oa / decided_adv if decided_adv else 0
    if oe or oa >= a.min_overrides or (decided_adv >= 5 and rate >= a.rate):
        print("\nPAUSE: the researcher is overruling both reviewers. Name the distinction behind these "
              "overrides, find other records it affects, and propose a dated criteria amendment before "
              "adjudication continues.")
    else:
        print("\nno pattern threshold reached")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)

    v = sp.add_parser("validate")
    v.add_argument("--records", required=True)
    v.add_argument("--screen", required=True)
    v.add_argument("--reasons", help="comma-separated allowed EX reason codes")
    v.set_defaults(fn=cmd_validate)

    r = sp.add_parser("reconcile")
    r.add_argument("--records", required=True)
    r.add_argument("--r1", required=True)
    r.add_argument("--r2", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--seed", type=int, required=True, help="record this in the methods log")
    r.add_argument("--sample-frac", type=float, default=0.10)
    r.add_argument("--min-check", type=int, default=10,
                   help="minimum check sample (all agreed exclusions if fewer); default 10")
    r.add_argument("--locked", help="CSV id,decision[,reason,note] of researcher rulings to carry forward")
    r.add_argument("--context-kept", action="store_true",
                   help="retain agreed context records for review")
    r.set_defaults(fn=cmd_reconcile)

    o = sp.add_parser("overrides")
    o.add_argument("--reconciliation", required=True)
    o.add_argument("--min-overrides", type=int, default=3,
                   help="pause when this many agreed advances are overruled; default 3")
    o.add_argument("--rate", type=float, default=0.2,
                   help="or when this share of decided agreed advances is overruled; default 0.2")
    o.set_defaults(fn=cmd_overrides)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
