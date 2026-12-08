#!/usr/bin/env python3
"""Verify PDFs, extract page-marked full texts, validate full-text reviewer
outputs, reconcile two screens and check final PRISMA 2020 full-text counts.

Standard library only. PDF extraction requires pdftotext (Poppler); validation,
reconciliation and summary run on page-marked text and CSV files with no
external tools.

Subcommands
  check-pdfs         verify mapped PDFs exist, have text, match titles, flag preprints
  pages              write page-marked text of one PDF or a mapped batch
  validate-fulltext  check one reviewer CSV; verify every quotation on its cited page
  reconcile          merge two validated reviewer CSVs and report agreement and kappa
  summary            check researcher decisions and print verified PRISMA 2020 counts

Full-text reviewer CSV:
  id,decision,exclusion_reason,...,answer_to_question,evidence,confidence
Evidence cell:
  "quotation" (p. 4) | "quotation" (pp. 4-5)   (PDF page numbers; range only across
  one page break)
Map CSV:
  id,file[,title,first_author,year,doi,question]
"""
import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata

MARKER_FMT = "===== PDF PAGE {} ====="
MARKER_RE = re.compile(r"^===== PDF PAGE (\d+) =====\s*$", re.M)
EDGE = 400  # normalised characters allowed for a footer or running header at a page break
MIN_TEXT_WORDS = 30
PREPRINT_RE = re.compile(
    r"\b(?:preprint|arxiv|medrxiv|biorxiv|ssrn|research\s+square|"
    r"accepted\s+manuscript|author\s+accepted|not\s+peer[- ]reviewed|"
    r"working\s+paper)\b",
    re.I,
)
DECISIONS = ("INCLUDE", "EXCLUDE", "UNSURE")
POSITIVE = {"INCLUDE", "UNSURE"}


def load_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def id_key(x):
    s = str(x)
    return (0, int(s), s) if s.isdigit() else (1, s)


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
    pe = sum(
        (sum(a == l for a, _ in pairs) / n) * (sum(b == l for _, b in pairs) / n)
        for l in labels
    )
    return po, (po - pe) / (1 - pe) if pe < 1 else float("nan")


def pdf_pages(path):
    if not shutil.which("pdftotext"):
        sys.exit("error: pdftotext not found (install Poppler: brew install poppler / apt install poppler-utils)")
    # reading order (no -layout); pdftotext separates pages with form feeds
    out = subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"error: pdftotext failed on {path}: {out.stderr.strip()}")
    pages = out.stdout.split("\f")
    if pages and not pages[-1].strip():
        pages = pages[:-1]
    return pages


def read_marked_pages(path):
    """Read a page-marked text file written by `pages` and return list of page texts (1-indexed order)."""
    raw = open(path, encoding="utf-8-sig").read()
    matches = list(MARKER_RE.finditer(raw))
    if not matches:
        sys.exit(f"error: no page markers ({MARKER_FMT.format('N')}) found in {path}")
    pages = []
    for idx, m in enumerate(matches):
        expected = idx + 1
        got = int(m.group(1))
        if got != expected:
            sys.exit(f"error: expected page marker {expected}, found {got} in {path}")
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(raw)
        pages.append(raw[start:end].strip())
    return pages


def load_titles_from_records(path):
    """Load id -> title mapping from JSONL or CSV."""
    titles = {}
    if path.lower().endswith(".jsonl"):
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    titles[str(rec["id"]).strip()] = (rec.get("title") or "").strip()
    else:
        for r in load_csv(path):
            i = str(r.get("id") or r.get("ID") or "").strip()
            t = (r.get("title") or r.get("Title") or "").strip()
            if i:
                titles[i] = t
    return titles


# ---------------------------------------------------------------- check-pdfs

def title_in_front(title, front_text):
    """True if title appears in the first pages (exact normalised match or >=75% of content tokens)."""
    tw = words(title)
    if not tw:
        return True
    front_joined = "".join(words(front_text))
    if "".join(tw) in front_joined:
        return True
    front_set = set(words(front_text))
    sig = [w for w in tw if len(w) >= 4] or tw
    hits = sum(w in front_set for w in sig)
    return hits / len(sig) >= 0.75


def cmd_check_pdfs(a):
    if bool(a.pdf_dir) == bool(a.pages_dir):
        sys.exit("error: give exactly one of --pdf-dir or --pages-dir")
    rows = load_csv(a.map)
    extra_titles = load_titles_from_records(a.records) if a.records else {}
    problems = []
    warnings = []
    seen_ids = set()
    seen_files = {}

    for r in rows:
        i = str(r.get("id", "")).strip()
        fn = (r.get("file") or "").strip()
        title = (r.get("title") or extra_titles.get(i, "")).strip()
        if not i:
            problems.append("map row with empty id")
            continue
        if i in seen_ids:
            problems.append(f"{i}: repeated ID in map")
            continue
        seen_ids.add(i)
        if fn:
            if fn in seen_files:
                warnings.append(f"{i}: shares filename {fn!r} with {seen_files[fn]}")
            else:
                seen_files[fn] = i

        if a.pages_dir:
            cand = os.path.join(a.pages_dir, f"{i}.txt")
            if not os.path.isfile(cand) and fn:
                cand = os.path.join(a.pages_dir, fn)
            if not os.path.isfile(cand):
                problems.append(f"{i}: page-marked text not found ({i}.txt)")
                continue
            pages = read_marked_pages(cand)
        else:
            if not fn:
                problems.append(f"{i}: no filename in map")
                continue
            cand = os.path.join(a.pdf_dir, fn)
            if not os.path.isfile(cand):
                problems.append(f"{i}: PDF not found: {fn}")
                continue
            pages = pdf_pages(cand)

        total_words = sum(len(words(p)) for p in pages)
        if total_words < MIN_TEXT_WORDS:
            problems.append(f"{i}: only {total_words} extractable word(s) ({len(pages)} pages) — likely scanned PDF needing OCR")
            continue

        front = "\n".join(pages[:3])
        if title and not title_in_front(title, front):
            problems.append(f"{i}: title not matched in first 3 pages ({fn or i})")
        m = PREPRINT_RE.search(front)
        if m:
            warnings.append(f"{i}: possible preprint or manuscript ({m.group(0)!r} in first 3 pages; verify published pagination)")

    print(f"checked: {len(seen_ids)} mapped record(s)")
    if warnings:
        print(f"warnings ({len(warnings)}):")
        for w in warnings:
            print("  WARN " + w)
    if problems:
        print("FAIL")
        for p in problems:
            print("  " + p)
        sys.exit(1)
    print("PASS")


# ---------------------------------------------------------------- pages

def write_pages_file(pdf_path, out_path):
    pages = pdf_pages(pdf_path)
    with open(out_path, "w", encoding="utf-8") as f:
        for n, p in enumerate(pages, 1):
            f.write(MARKER_FMT.format(n) + "\n" + p.rstrip() + "\n\n")
    total_words = sum(len(words(p)) for p in pages)
    note = " (WARN: very little extractable text; check if scanned)" if total_words < MIN_TEXT_WORDS else ""
    print(f"{len(pages)} pages ({total_words} words) written to {out_path}{note}")
    return len(pages)


def cmd_pages(a):
    single = bool(a.pdf or a.out)
    batch = bool(a.pdf_dir or a.map or a.out_dir)
    if single and batch:
        sys.exit("error: use either (--pdf and --out) or (--pdf-dir, --map and --out-dir)")
    if single:
        if not (a.pdf and a.out):
            sys.exit("error: single mode requires both --pdf and --out")
        write_pages_file(a.pdf, a.out)
        return
    if not (a.pdf_dir and a.map and a.out_dir):
        sys.exit("error: batch mode requires --pdf-dir, --map and --out-dir")
    os.makedirs(a.out_dir, exist_ok=True)
    rows = load_csv(a.map)
    for r in rows:
        i = str(r.get("id", "")).strip()
        fn = (r.get("file") or "").strip()
        if not i or not fn:
            sys.exit(f"error: map row missing id or file: {r}")
        src = os.path.join(a.pdf_dir, fn)
        if not os.path.isfile(src):
            sys.exit(f"error: PDF not found for {i}: {src}")
        dst = os.path.join(a.out_dir, f"{i}.txt")
        write_pages_file(src, dst)


# ---------------------------------------------------------------- validate-fulltext

QUOTE = re.compile(
    r'^\s*["“”](?P<q>.+)["“”]\s*\((?P<pp>pp?)\.\s*(?P<a>\d+)(?:\s*[–-]\s*(?P<b>\d+))?\)\s*$',
    re.S,
)
BAD_REF = "bad page reference"


def parse_evidence(evidence):
    """Yield (quotation, first page, last page) or (raw part, None/BAD_REF, None)."""
    for part in re.split(r"\s*\|\s*", evidence or ""):
        if not part.strip():
            continue
        m = QUOTE.match(part)
        if not m:
            yield part.strip(), None, None
            continue
        p1 = int(m["a"])
        p2 = int(m["b"]) if m["b"] else p1
        if (m["pp"] == "p") != (p2 == p1) or p2 not in (p1, p1 + 1):
            yield part.strip(), BAD_REF, None
            continue
        yield m["q"], p1, p2


def on_pages(needle, page, next_page=None):
    """True if needle is on page, or (two-page citation) starts on page and ends on next_page.
    Page headers and footers sit between the two parts, so the halves are matched separately."""
    if needle in page:
        return True
    if next_page is None:
        return False
    if needle in next_page:
        return True
    for k in range(1, len(needle)):
        head, tail = needle[:k], needle[k:]
        i = page.rfind(head)
        if i < 0 or len(page) - (i + len(head)) > EDGE:
            continue
        j = next_page.find(tail)
        if 0 <= j <= EDGE:
            return True
    return False


def cmd_validate_fulltext(a):
    if a.pages_dir and a.pdf_dir:
        sys.exit("error: give either --pages-dir or --pdf-dir (with --map), not both")
    if bool(a.pdf_dir) and not a.map:
        sys.exit("error: --pdf-dir requires --map")

    rows = load_csv(a.screen)
    problems = []
    ids = [str(r.get("id", "")).strip() for r in rows]
    if len(set(ids)) != len(ids):
        problems.append("repeated IDs")
    if a.ids:
        want = {x.strip() for x in a.ids.split(",") if x.strip()}
        if set(ids) != want:
            problems.append(
                f"IDs differ from expected: missing {sorted(want - set(ids), key=id_key)}, "
                f"extra {sorted(set(ids) - want, key=id_key)}"
            )
    allowed_reasons = {y.strip() for y in a.reasons.split(",") if y.strip()} if a.reasons else set()
    for r in rows:
        i = str(r.get("id", "")).strip()
        d = (r.get("decision") or "").strip()
        x = (r.get("exclusion_reason") or "").strip()
        if d not in DECISIONS:
            problems.append(f"{i}: invalid decision {d!r}")
        if (d == "EXCLUDE") != bool(x):
            problems.append(f"{i}: exclusion_reason must be given exactly when EXCLUDE")
        parts = list(parse_evidence(r.get("evidence")))
        if not parts:
            problems.append(f"{i}: no evidence quotation")
        if "confidence" in r and (r.get("confidence") or "").strip() not in ("high", "medium", "low"):
            problems.append(f"{i}: confidence must be high, medium or low")
        if "answer_to_question" in r and not (r.get("answer_to_question") or "").strip():
            problems.append(f"{i}: answer_to_question is empty")
        if allowed_reasons and d == "EXCLUDE" and x not in allowed_reasons:
            problems.append(f"{i}: unknown exclusion_reason {x!r}")
        for q, p1, _ in parts:
            if p1 is None:
                problems.append(f"{i}: evidence not in the form \"quotation\" (p. N): {q[:80]!r}")
            elif p1 == BAD_REF:
                problems.append(f"{i}: use (p. N) for one page or (pp. N-M) for two adjacent pages only: {q[:80]!r}")
            elif re.search(r"\.\.\.|…", q):
                problems.append(f"{i}: quotation contains an ellipsis; quote one continuous passage: {q[:80]!r}")

    total = found = 0
    if a.pages_dir or a.pdf_dir:
        files = {str(m["id"]).strip(): (m.get("file") or "").strip() for m in load_csv(a.map)} if a.map else {}
        for r in rows:
            i = str(r.get("id", "")).strip()
            if a.pages_dir:
                cand = os.path.join(a.pages_dir, f"{i}.txt")
                if not os.path.isfile(cand) and files.get(i):
                    cand = os.path.join(a.pages_dir, files[i])
                if not os.path.isfile(cand):
                    problems.append(f"{i}: page-marked text not found: {i}.txt")
                    continue
                raw_pages = read_marked_pages(cand)
            else:
                f = files.get(i)
                if not f:
                    problems.append(f"{i}: no file in map")
                    continue
                path = os.path.join(a.pdf_dir, f)
                if not os.path.isfile(path):
                    problems.append(f"{i}: PDF not found: {f}")
                    continue
                raw_pages = pdf_pages(path)

            pages = ["".join(words(p)) for p in raw_pages]
            for q, p1, p2 in parse_evidence(r.get("evidence")):
                if p1 is None or p1 == BAD_REF:
                    continue
                total += 1
                needle = "".join(words(q))
                if len(needle) < 12:
                    problems.append(f"{i}: quotation too short to verify: {q!r}")
                    continue
                if not (1 <= p1 <= p2 <= len(pages)):
                    problems.append(f"{i}: page {p1}-{p2} outside the document's {len(pages)} pages: {q[:60]!r}")
                    continue
                if on_pages(needle, pages[p1 - 1], pages[p2 - 1] if p2 != p1 else None):
                    found += 1
                    continue
                elsewhere = [n for n, p in enumerate(pages, 1) if needle in p]
                if elsewhere:
                    problems.append(f"{i}: quotation is on PDF page {elsewhere}, not the cited page {p1}: {q[:60]!r}")
                else:
                    problems.append(f"{i}: quotation not found as one continuous passage in the text: {q[:60]!r}")
        print(f"quotations on their cited page: {found} of {total}")
    else:
        print("quotations not checked against texts (give --pages-dir, or --pdf-dir and --map)")

    counts = {}
    for r in rows:
        dk = (r.get("decision") or "").strip()
        counts[dk] = counts.get(dk, 0) + 1
    print(f"rows: {len(rows)}; " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    if problems:
        print("FAIL")
        for p in problems:
            print("  " + p)
        sys.exit(1)
    print("PASS")


# ---------------------------------------------------------------- reconcile

def ft_tier(d1, d2):
    if d1 != d2:
        return "disagreement"
    if d1 == "UNSURE":
        return "unsure"
    if d1 == "INCLUDE":
        return "agreed-include"
    return "agreed-exclude"


def cmd_reconcile(a):
    rows1, rows2 = load_csv(a.r1), load_csv(a.r2)
    s1 = {str(r["id"]).strip(): r for r in rows1}
    s2 = {str(r["id"]).strip(): r for r in rows2}
    for name, rows_, s in (("r1", rows1, s1), ("r2", rows2, s2)):
        if len(rows_) != len(s):
            sys.exit(f"error: {name} has repeated IDs; run validate-fulltext first")
    if set(s1) != set(s2):
        sys.exit("error: r1 and r2 IDs do not match; run validate-fulltext first")

    meta = {}
    if a.map:
        for m in load_csv(a.map):
            meta[str(m["id"]).strip()] = m

    ids = sorted(s1, key=id_key)
    fields = [
        "id", "file", "title", "first_author", "year", "doi", "question",
        "r1_decision", "r1_reason", "r1_answer", "r1_evidence", "r1_confidence",
        "r2_decision", "r2_reason", "r2_answer", "r2_evidence", "r2_confidence",
        "review_tier", "reason_match",
        "researcher_decision", "researcher_reason", "researcher_note", "shared_evidence_group",
    ]
    tiers = {}
    reason_mismatches = []
    pairs_bin = []
    pairs_all = []

    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for i in ids:
            x1, x2 = s1[i], s2[i]
            m = meta.get(i, {})
            d1 = (x1.get("decision") or "").strip()
            d2 = (x2.get("decision") or "").strip()
            r1 = (x1.get("exclusion_reason") or "").strip()
            r2 = (x2.get("exclusion_reason") or "").strip()
            t = ft_tier(d1, d2)
            tiers[t] = tiers.get(t, 0) + 1
            pairs_bin.append((d1 in POSITIVE, d2 in POSITIVE))
            pairs_all.append((d1, d2))
            rm = ""
            if t == "agreed-exclude":
                rm = "yes" if r1 == r2 else "no"
                if rm == "no":
                    reason_mismatches.append(f"{i} ({r1} vs {r2})")
            w.writerow({
                "id": i,
                "file": (m.get("file") or "").strip(),
                "title": (m.get("title") or "").strip(),
                "first_author": (m.get("first_author") or m.get("authors") or "").strip(),
                "year": (m.get("year") or "").strip(),
                "doi": (m.get("doi") or "").strip(),
                "question": (m.get("question") or "").strip(),
                "r1_decision": d1,
                "r1_reason": r1,
                "r1_answer": (x1.get("answer_to_question") or "").strip(),
                "r1_evidence": (x1.get("evidence") or "").strip(),
                "r1_confidence": (x1.get("confidence") or "").strip(),
                "r2_decision": d2,
                "r2_reason": r2,
                "r2_answer": (x2.get("answer_to_question") or "").strip(),
                "r2_evidence": (x2.get("evidence") or "").strip(),
                "r2_confidence": (x2.get("confidence") or "").strip(),
                "review_tier": t,
                "reason_match": rm,
                "researcher_decision": "",
                "researcher_reason": "",
                "researcher_note": "",
                "shared_evidence_group": "",
            })

    po_b, k_b = kappa(pairs_bin)
    po_a, k_a = kappa(pairs_all)
    identical = sum(a_ == b_ for a_, b_ in pairs_all)
    print(f"records: {len(ids)}; identical decisions: {identical}")
    print(f"include-or-unsure vs exclude: raw agreement {po_b:.1%}, Cohen's kappa {fk(k_b)}")
    print(f"all three codes: raw agreement {po_a:.1%}, Cohen's kappa {fk(k_a)}")
    for key in ("disagreement", "unsure", "agreed-include", "agreed-exclude"):
        print(f"  {key}: {tiers.get(key, 0)}")
    if reason_mismatches:
        print("agreed-exclude reason mismatches: " + ", ".join(reason_mismatches))
    print(f"written: {a.out}")


# ---------------------------------------------------------------- summary

def cmd_summary(a):
    rows = load_csv(a.reconciliation)
    allowed_reasons = {y.strip() for y in a.reasons.split(",") if y.strip()} if a.reasons else set()
    problems = []
    seen = set()
    included = []
    excluded = []
    reasons_count = {}
    groups = {}

    for r in rows:
        i = str(r.get("id", "")).strip()
        if i in seen:
            problems.append(f"{i}: repeated ID")
            continue
        seen.add(i)
        d = (r.get("researcher_decision") or "").strip()
        reason = (r.get("researcher_reason") or "").strip()
        grp = (r.get("shared_evidence_group") or "").strip()
        if not d:
            problems.append(f"{i}: researcher_decision is blank (pending)")
            continue
        if d not in ("INCLUDE", "EXCLUDE"):
            problems.append(f"{i}: final researcher_decision must be INCLUDE or EXCLUDE (got {d!r})")
            continue
        if d == "EXCLUDE":
            if not reason:
                problems.append(f"{i}: EXCLUDE without researcher_reason (required by PRISMA 2020)")
            elif allowed_reasons and reason not in allowed_reasons:
                problems.append(f"{i}: unknown researcher_reason {reason!r}")
            else:
                reasons_count[reason] = reasons_count.get(reason, 0) + 1
            excluded.append(i)
        else:
            if reason:
                problems.append(f"{i}: researcher_reason {reason!r} given for INCLUDE")
            included.append(i)
            if grp:
                groups.setdefault(grp, []).append(i)

    assessed = len(seen)
    if a.sought is not None or a.not_retrieved is not None:
        if a.sought is None or a.not_retrieved is None:
            problems.append("give both --sought and --not-retrieved to check retrieval arithmetic")
        else:
            if a.sought - a.not_retrieved != assessed:
                problems.append(
                    f"retrieval arithmetic mismatch: sought ({a.sought}) - not retrieved ({a.not_retrieved}) "
                    f"!= assessed ({assessed})"
                )

    reason_sum = sum(reasons_count.values())
    if not problems and (len(included) + len(excluded) != assessed or reason_sum != len(excluded)):
        problems.append("internal PRISMA count mismatch")

    ungrouped_inc = [i for i in included if not any(i in members for members in groups.values())]
    unique_studies = len(ungrouped_inc) + len(groups)

    if a.sought is not None and a.not_retrieved is not None:
        print(f"Reports sought for retrieval: {a.sought}")
        print(f"Reports not retrieved: {a.not_retrieved}")
    print(f"Reports assessed for eligibility: {assessed}")
    print(f"Reports excluded at full text: {len(excluded)}")
    if reasons_count:
        print("  by reason: " + "; ".join(f"{k} {v}" for k, v in sorted(reasons_count.items(), key=lambda x: (-x[1], x[0]))))
    print(f"Reports of included studies: {len(included)}")
    if groups:
        print(f"Studies included in review (grouping shared evidence): {unique_studies}")
        for grp, members in sorted(groups.items()):
            print(f"  shared_evidence_group {grp}: {', '.join(sorted(members, key=id_key))}")
    else:
        print(f"Studies included in review: {unique_studies}")

    if problems:
        print("FAIL")
        for p in problems:
            print("  " + p)
        sys.exit(1)
    print("PASS")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)

    c = sp.add_parser("check-pdfs")
    c.add_argument("--map", required=True, help="CSV with columns id,file[,title]")
    c.add_argument("--pdf-dir", help="folder containing PDFs")
    c.add_argument("--pages-dir", help="folder containing page-marked <id>.txt files (no pdftotext needed)")
    c.add_argument("--records", help="optional JSONL or CSV holding id and title columns")
    c.set_defaults(fn=cmd_check_pdfs)

    p = sp.add_parser("pages")
    p.add_argument("--pdf", help="single PDF input")
    p.add_argument("--out", help="single page-marked .txt output")
    p.add_argument("--pdf-dir", help="batch mode: folder of PDFs")
    p.add_argument("--map", help="batch mode: CSV with columns id,file")
    p.add_argument("--out-dir", help="batch mode: output folder for <id>.txt files")
    p.set_defaults(fn=cmd_pages)

    f = sp.add_parser("validate-fulltext")
    f.add_argument("--screen", required=True)
    f.add_argument("--ids", help="comma-separated expected IDs")
    f.add_argument("--pages-dir", help="folder of page-marked <id>.txt files (no pdftotext needed)")
    f.add_argument("--pdf-dir", help="folder of PDFs (requires --map and pdftotext)")
    f.add_argument("--map", help="CSV with columns id,file")
    f.add_argument("--reasons", help="comma-separated allowed exclusion reason codes")
    f.set_defaults(fn=cmd_validate_fulltext)

    r = sp.add_parser("reconcile")
    r.add_argument("--r1", required=True)
    r.add_argument("--r2", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--map", help="optional CSV with id,file,title,first_author,year,doi,question")
    r.set_defaults(fn=cmd_reconcile)

    s = sp.add_parser("summary")
    s.add_argument("--reconciliation", required=True)
    s.add_argument("--reasons", help="comma-separated allowed researcher_reason codes")
    s.add_argument("--sought", type=int, help="optional PRISMA reports sought for retrieval")
    s.add_argument("--not-retrieved", type=int, help="optional PRISMA reports not retrieved")
    s.set_defaults(fn=cmd_summary)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
