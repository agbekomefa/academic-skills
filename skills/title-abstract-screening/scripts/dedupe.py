#!/usr/bin/env python3
"""Find duplicate records that a reference manager missed.

Matches on DOI (case ignored, URL prefix stripped) or on normalised title
(letters and digits only, case ignored). Groups are transitive. The script only
proposes pairs; it changes nothing. Check every title-only match by hand.

Input: CSV or JSONL with at least `id` and `title`; `doi`, `database`,
`first_author` (or `authors`), `year`, `source` are used when present.
Column names are matched without regard to case, spaces or hyphens, and common
export headers are accepted: `ID`, `Record ID`, `Key`, `Article Title`,
`Author(s)`, `Source title`, `Journal`, `Publication Year`.

Usage:
  python3 -I dedupe.py records.jsonl --out candidates.csv [--prefer Scopus]
"""
import argparse
import csv
import json
import re
import sys
import unicodedata


ALIASES = {
    "record_id": "id", "key": "id", "recordid": "id",
    "article_title": "title", "document_title": "title",
    "author": "authors", "author_s": "authors", "author_full_names": "authors",
    "source_title": "source", "journal": "source", "publication_title": "source",
    "publication_year": "year", "py": "year",
}


def norm_key(k):
    k = re.sub(r"[^a-z0-9]+", "_", (k or "").strip().lower()).strip("_")
    return ALIASES.get(k, k)


def load(path):
    if path.endswith(".jsonl"):
        with open(path, encoding="utf-8") as f:
            rows = [json.loads(line) for line in f if line.strip()]
    else:
        with open(path, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        n = {}
        for k, v in r.items():
            nk = norm_key(k)
            if nk not in n or not n[nk]:
                n[nk] = v
        out.append(n)
    if out and ("id" not in out[0] or "title" not in out[0]):
        sys.exit("error: need an id and a title column; found: " + ", ".join(rows[0].keys()))
    return out


def norm_doi(d):
    d = (d or "").strip().lower()
    d = re.sub(r"^(https?://)?(dx\.)?doi\.org/", "", d)
    d = re.sub(r"^doi:\s*", "", d)
    return d


def norm_title(t):
    t = unicodedata.normalize("NFKD", t or "")
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", t.lower())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("records")
    ap.add_argument("--out", required=True, help="CSV of candidate duplicate groups")
    ap.add_argument("--prefer", help="database whose copy is kept by default (e.g. Scopus)")
    ap.add_argument("--min-title", type=int, default=20,
                    help="ignore normalised titles shorter than this (default 20)")
    a = ap.parse_args()

    recs = load(a.records)
    ids = [str(r["id"]) for r in recs]
    if len(set(ids)) != len(ids):
        sys.exit("error: duplicate IDs in input")
    by_id = {str(r["id"]): r for r in recs}

    parent = {i: i for i in ids}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        parent[find(x)] = find(y)

    doi_idx, title_idx = {}, {}
    for r in recs:
        i = str(r["id"])
        d = norm_doi(r.get("doi"))
        t = norm_title(r.get("title"))
        if d:
            doi_idx.setdefault(d, []).append(i)
        if len(t) >= a.min_title:
            title_idx.setdefault(t, []).append(i)
    for group in list(doi_idx.values()) + list(title_idx.values()):
        for other in group[1:]:
            union(group[0], other)

    groups = {}
    for i in ids:
        groups.setdefault(find(i), []).append(i)
    groups = [g for g in groups.values() if len(g) > 1]

    rows = []
    for n, g in enumerate(sorted(groups, key=lambda g: norm_title(by_id[g[0]].get("title"))), 1):
        dois = {norm_doi(by_id[i].get("doi")) for i in g} - {""}
        titles = {norm_title(by_id[i].get("title")) for i in g}
        if len(titles) == 1 and len(dois) == 1:
            match = "doi+title"
        elif len(dois) == 1 and all(norm_doi(by_id[i].get("doi")) for i in g):
            match = "doi-only (check)"
        elif len(titles) == 1:
            match = "title-only (check)"
        else:
            match = "mixed (check)"
        keep = None
        if a.prefer:
            pref = [i for i in g if (by_id[i].get("database") or "").lower() == a.prefer.lower()]
            keep = pref[0] if len(pref) == 1 else None
        for i in g:
            r = by_id[i]
            rows.append({
                "group": n, "id": i, "match": match,
                "suggested": "" if keep is None else ("keep" if i == keep else "remove"),
                "database": r.get("database", ""), "first_author": r.get("first_author") or r.get("authors", ""),
                "year": r.get("year", ""), "title": r.get("title", ""),
                "source": r.get("source", ""), "doi": r.get("doi", ""),
            })

    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["group", "id"])
        w.writeheader()
        w.writerows(rows)

    kinds = {}
    for g in {r["group"]: r["match"] for r in rows}.values():
        kinds[g] = kinds.get(g, 0) + 1
    print(f"records: {len(recs)}; duplicate groups: {len(groups)}; "
          f"records in groups: {sum(len(g) for g in groups)}")
    for k, v in sorted(kinds.items()):
        print(f"  {k}: {v}")
    print(f"written: {a.out}")


if __name__ == "__main__":
    main()
