#!/usr/bin/env python3
"""Deterministic syntax, seed-paper recall and PRISMA-S log checks for search-strategy.

Standard library only (Python 3.10+). Makes no network calls.

Subcommands:
  syntax      Check Boolean search syntax and database-specific limits.
  seed-check  Check whether a database export (CSV or RIS) retrieves benchmark seed papers.
  log-check   Audit a PRISMA-S search log (CSV or Markdown table) for completeness and syntax.

Examples:
  python3 check_query.py syntax --db scopus --query 'TITLE-ABS-KEY(("mass timber" OR "cross-laminated timber") AND ("adoption" OR "uptake"))'
  python3 check_query.py syntax --batch queries.csv
  python3 check_query.py seed-check --seeds seeds.csv --results scopus-export.csv
  python3 check_query.py log-check --log search-log_v1.csv --require-all-executed
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import unicodedata
from dataclasses import dataclass, field


DB_ALIASES = {
    "generic": "generic",
    "canonical": "generic",
    "scopus": "scopus",
    "wos": "wos",
    "web of science": "wos",
    "web of science core collection": "wos",
    "pubmed": "pubmed",
    "medline": "pubmed",
    "pubmed/medline": "pubmed",
    "sciencedirect": "sciencedirect",
    "science direct": "sciencedirect",
    "ebsco": "ebsco",
    "ebscohost": "ebsco",
    "cinahl": "ebsco",
    "business source": "ebsco",
    "business source complete": "ebsco",
    "proquest": "proquest",
    "ieee": "ieee",
    "ieee xplore": "ieee",
}

SUPPORTED_DBS = ("generic", "scopus", "wos", "pubmed", "sciencedirect", "ebsco", "proquest", "ieee")

CURLY_QUOTES = ("\u201c", "\u201d", "\u2018", "\u2019")
INVISIBLE_CHARS = ("\u00a0", "\u200b", "\u200c", "\u200d", "\ufeff")

UNVERIFIED_RE = re.compile(r"\[\s*UNVERIFIED\b[^\]]*\]?", re.I)

# Field wrappers that can surround an entire query
OUTER_WRAPPER_RE = re.compile(
    r"^(?:TITLE-ABS-KEY|TITLE-ABS|TITLE|ABS|AUTHKEY|KEY|INDEXTERMS|noft|ti|ab|su|TS\s*=|TI\s*=|AB\s*=|AK\s*=)\s*(\(.*)$",
    re.S | re.I,
)


def normalise_db(name: str) -> str:
    raw = (name or "").strip().lower()
    if raw in DB_ALIASES:
        return DB_ALIASES[raw]
    # Handle labelled variants like "ScienceDirect (sub-query 1)" or "Scopus - Main"
    base = re.split(r"[\(\[\-–—:]", raw, maxsplit=1)[0].strip()
    if base in DB_ALIASES:
        return DB_ALIASES[base]
    for alias, canon in DB_ALIASES.items():
        if alias != "generic" and alias in raw:
            return canon
    return "generic"


@dataclass
class SyntaxResult:
    database: str
    query: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    counts: dict[str, int] = field(default_factory=dict)
    and_blocks: int = 0

    @property
    def ok(self) -> bool:
        return not self.errors


def _mask_quotes_and_braces(query: str) -> tuple[str, list[str]]:
    """Replace straight double-quoted strings and balanced {...} phrases with placeholders.

    Returns (masked_text, structural_errors).
    """
    errors: list[str] = []
    out: list[str] = []
    i = 0
    n = len(query)
    while i < n:
        ch = query[i]
        if ch == '"':
            j = i + 1
            while j < n and query[j] != '"':
                j += 1
            if j >= n:
                errors.append("unmatched double quote '\"'")
                out.append(" __QUOTED__ ")
                break
            out.append(" __QUOTED__ ")
            i = j + 1
        elif ch == "{":
            j = i + 1
            depth = 1
            while j < n and depth > 0:
                if query[j] == "{":
                    depth += 1
                elif query[j] == "}":
                    depth -= 1
                j += 1
            if depth != 0:
                errors.append("unmatched opening brace '{'")
                out.append(" __BRACED__ ")
                break
            out.append(" __BRACED__ ")
            i = j
        elif ch == "}":
            errors.append("unmatched closing brace '}'")
            i += 1
        else:
            out.append(ch)
            i += 1
    return "".join(out), errors


def _strip_outer_wrappers(masked: str) -> str:
    """Unwrap a single outer database field wrapper or redundant outer parentheses."""
    s = masked.strip()
    while True:
        changed = False
        # Strip outer field wrapper if its matching ')' is at the very end
        m = OUTER_WRAPPER_RE.match(s)
        if m:
            rest = m.group(1)
            if _outer_parens_wrap_entire(rest):
                s = rest[1:-1].strip()
                changed = True
                continue
        if _outer_parens_wrap_entire(s):
            s = s[1:-1].strip()
            changed = True
        if not changed:
            break
    return s


def _outer_parens_wrap_entire(s: str) -> bool:
    if len(s) < 2 or s[0] != "(" or s[-1] != ")":
        return False
    depth = 0
    for idx, ch in enumerate(s):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0 and idx != len(s) - 1:
                return False
            if depth < 0:
                return False
    return depth == 0


def _tokenize_boolean(masked: str) -> list[tuple[str, str]]:
    """Tokenize masked query into ('LPAREN'|'RPAREN'|'OP'|'TERM', text)."""
    tokens: list[tuple[str, str]] = []
    # Keep field tags like [tiab], [MeSH Terms], [tiab:~3] as single terms
    pat = re.compile(r"\(|\)|\[[^\]]*\]|[^\s\(\)\[\]]+")
    raw = pat.findall(masked)
    i = 0
    while i < len(raw):
        tok = raw[i]
        if tok == "(":
            tokens.append(("LPAREN", "("))
        elif tok == ")":
            tokens.append(("RPAREN", ")"))
        elif tok == "AND" and i + 1 < len(raw) and raw[i + 1] == "NOT":
            tokens.append(("OP", "AND NOT"))
            i += 1
        elif tok in ("AND", "OR", "NOT"):
            tokens.append(("OP", tok))
        else:
            tokens.append(("TERM", tok))
        i += 1
    return tokens


def check_syntax(query: str, database: str = "generic") -> SyntaxResult:
    db = normalise_db(database)
    res = SyntaxResult(database=db, query=query)

    if not query or not query.strip():
        res.errors.append("query is empty")
        return res

    # 1. Non-ASCII typography / invisible characters
    found_curly = sorted({c for c in CURLY_QUOTES if c in query})
    if found_curly:
        res.errors.append(
            f"typographic/curly quote characters found ({' '.join(found_curly)}); replace with straight ASCII quotes '\"'"
        )
    if any(c in query for c in INVISIBLE_CHARS):
        res.errors.append("non-breaking or zero-width whitespace found; replace with ordinary ASCII spaces")

    # 2. Unverified controlled vocabulary markers
    if UNVERIFIED_RE.search(query):
        res.errors.append(
            "contains [UNVERIFIED] controlled-vocabulary tag; verify the heading in the live database thesaurus and remove the tag before executing"
        )

    # 3. Mask straight quotes and braces
    masked, mask_errs = _mask_quotes_and_braces(query)
    res.errors.extend(mask_errs)

    # 4. Parenthesis balance and empty parentheses
    depth = 0
    for ch in masked:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                res.errors.append("unmatched closing parenthesis ')'")
                break
    if depth > 0:
        res.errors.append(f"unmatched opening parenthesis '(' ({depth} unclosed)")
    if re.search(r"\(\s*\)", masked):
        res.errors.append("empty parentheses '()' found")

    # 5. Lowercase/mixed-case standalone Boolean operators outside quotes/braces/brackets
    masked_no_brackets = re.sub(r"\[[^\]]*\]", " __TAG__ ", masked)
    lowercase_ops = sorted(set(re.findall(r"(?<![A-Za-z0-9_/-])\b(and|or|not|And|Or|Not)\b(?![A-Za-z0-9_/-])", masked_no_brackets)))
    if lowercase_ops:
        msg = f"non-uppercase Boolean operator(s) outside quotes: {', '.join(lowercase_ops)}; use uppercase AND, OR, NOT"
        if db == "generic":
            res.warnings.append(msg)
        else:
            res.errors.append(msg)

    # 6. Tokenize Boolean structure
    tokens = _tokenize_boolean(masked)

    and_count = 0
    or_count = 0
    not_count = 0
    and_not_count = 0
    for kind, val in tokens:
        if kind == "OP":
            if val == "AND":
                and_count += 1
            elif val == "OR":
                or_count += 1
            elif val == "NOT":
                not_count += 1
            elif val == "AND NOT":
                and_not_count += 1

    # ScienceDirect counts each Boolean word (AND, OR, NOT) towards its 8-connector limit
    connector_total = and_count + or_count + not_count + (2 * and_not_count)
    res.counts = {
        "AND": and_count,
        "OR": or_count,
        "NOT": not_count,
        "AND NOT": and_not_count,
        "total_connectors": connector_total,
    }

    # 7. Check leading/trailing/adjacent operators and mixed AND/OR in the same parenthesis group
    if tokens:
        first_kind, first_val = tokens[0]
        if first_kind == "OP" and first_val in ("AND", "OR", "AND NOT"):
            res.errors.append(f"dangling leading operator '{first_val}'")
        last_kind, last_val = tokens[-1]
        if last_kind == "OP":
            res.errors.append(f"dangling trailing operator '{last_val}'")

    group_ops: list[set[str]] = [set()]
    mixed_flagged = False
    for idx, (kind, val) in enumerate(tokens):
        if kind == "LPAREN":
            group_ops.append(set())
        elif kind == "RPAREN":
            if len(group_ops) > 1:
                ops = group_ops.pop()
                if "OR" in ops and ("AND" in ops or "AND NOT" in ops or "NOT" in ops):
                    if not mixed_flagged:
                        res.errors.append(
                            "mixed unparenthesised AND/OR (or NOT/OR) in the same group; wrap each OR block in parentheses to prevent precedence bugs"
                        )
                        mixed_flagged = True
        elif kind == "OP":
            group_ops[-1].add(val)

        if idx > 0:
            pk, pv = tokens[idx - 1]
            if pk == "OP" and kind == "OP":
                res.errors.append(f"consecutive Boolean operators '{pv} {val}'")
            if pk == "LPAREN" and kind == "OP" and val in ("AND", "OR", "AND NOT"):
                res.errors.append(f"operator '{val}' immediately after '('")
            if pk == "OP" and kind == "RPAREN":
                res.errors.append(f"operator '{pv}' immediately before ')'")

    if group_ops:
        root_ops = group_ops[0]
        if "OR" in root_ops and ("AND" in root_ops or "AND NOT" in root_ops or "NOT" in root_ops):
            if not mixed_flagged:
                res.errors.append(
                    "mixed unparenthesised AND/OR (or NOT/OR) at top level; wrap each OR block in parentheses to prevent precedence bugs"
                )

    # 8. Count top-level AND blocks (after stripping a single outer field wrapper)
    unwrapped = _strip_outer_wrappers(masked)
    unwrapped_tokens = _tokenize_boolean(unwrapped)
    lvl = 0
    top_ands = 0
    for kind, val in unwrapped_tokens:
        if kind == "LPAREN":
            lvl += 1
        elif kind == "RPAREN":
            lvl = max(0, lvl - 1)
        elif lvl == 0 and kind == "OP" and val == "AND":
            top_ands += 1
    res.and_blocks = top_ands + 1
    if res.and_blocks == 1 and (or_count > 0 or len(tokens) > 0):
        res.warnings.append("query has only 1 top-level concept block (no top-level AND); confirm whether a multi-concept search was intended")
    elif res.and_blocks > 4:
        res.warnings.append(
            f"query has {res.and_blocks} top-level AND blocks (recommended: 2–4); extra AND blocks often collapse recall"
        )

    # 9. Leading wildcard check (outside quotes)
    leading_wc = re.findall(r"(?<![A-Za-z0-9_])[\*\?][A-Za-z]{2,}", masked_no_brackets)
    if leading_wc:
        msg = f"leading wildcard term(s) found ({', '.join(leading_wc)})"
        if db in ("pubmed", "sciencedirect"):
            res.errors.append(msg + f"; not supported in {db}")
        else:
            res.warnings.append(msg + "; verify database support and performance")

    # 10. Database-specific syntax rules
    _apply_database_rules(query, masked, masked_no_brackets, tokens, res)

    return res


def _apply_database_rules(
    raw: str,
    masked: str,
    masked_no_brackets: str,
    tokens: list[tuple[str, str]],
    res: SyntaxResult,
) -> None:
    db = res.database

    has_scopus_field = bool(re.search(r"\b(?:TITLE-ABS-KEY|TITLE-ABS|AUTHKEY|INDEXTERMS)\s*\(", masked, re.I))
    has_wos_field = bool(re.search(r"\b(?:TS|TI|AB|AK|KP|SO|PY)\s*=", masked))
    has_pubmed_tag = bool(re.search(r"\[(?:tiab|Title/Abstract|ti|Title|tw|Text Word|MeSH(?:\s+Terms)?|mh(?::noexp)?|majr|pt|la|dp)\]", masked, re.I))
    has_proquest_field = bool(re.search(r"\bnoft\s*\(", masked, re.I))
    has_pubmed_prox = bool(re.search(r"\[(?:tiab|Title/Abstract|ti|Title|ad|Affiliation):~\d+\]", masked, re.I))

    has_w_slash = bool(re.search(r"\bW/\d+\b", masked_no_brackets, re.I))
    has_pre_slash = bool(re.search(r"\bPRE/\d+\b", masked_no_brackets, re.I))
    has_near_slash = bool(re.search(r"\bNEAR/\d+\b", masked_no_brackets, re.I))
    has_onear_slash = bool(re.search(r"\bONEAR/\d+\b", masked_no_brackets, re.I))

    if db == "scopus":
        if res.counts.get("NOT", 0) > 0:
            res.errors.append("Scopus requires 'AND NOT' rather than bare 'NOT'")
        if has_near_slash or has_onear_slash or has_pubmed_prox:
            res.errors.append("cross-database proximity syntax detected; Scopus uses W/n (any order) or PRE/n (ordered)")
        if has_wos_field or has_pubmed_tag or has_proquest_field:
            res.errors.append("non-Scopus field tag detected (TS=, [tiab]/[MeSH], or noft); use Scopus field codes such as TITLE-ABS-KEY(...)")

    elif db == "wos":
        if has_w_slash or has_pre_slash or has_pubmed_prox:
            res.errors.append("cross-database proximity syntax detected; Web of Science uses NEAR/n")
        if has_scopus_field or has_pubmed_tag or has_proquest_field:
            res.errors.append("non-Web of Science field tag detected; use WoS tags such as TS=(...), TI=(...), AB=(...)")
        short_trunc = re.findall(r"(?<![A-Za-z0-9_])([A-Za-z]{1,2})\*", raw)
        if short_trunc:
            res.errors.append(
                f"Web of Science requires at least 3 characters before right truncation '*': {', '.join(s + '*' for s in short_trunc)}"
            )

    elif db == "pubmed":
        if "?" in raw or "$" in raw:
            res.errors.append("PubMed does not support '?' or '$' wildcards; list spelling variants explicitly with OR")
        short_trunc = re.findall(r"(?<![A-Za-z0-9_])([A-Za-z]{1,3})\*", raw)
        if short_trunc:
            res.errors.append(
                f"PubMed requires at least 4 characters before '*' truncation: {', '.join(s + '*' for s in short_trunc)}"
            )
        if has_w_slash or has_pre_slash or has_near_slash or has_onear_slash:
            res.errors.append('cross-database proximity syntax detected; PubMed proximity uses "word1 word2"[tiab:~N]')
        if has_scopus_field or has_wos_field or has_proquest_field:
            res.errors.append("non-PubMed field tag detected; use postfix tags such as [tiab] and verified [MeSH Terms]")
        if not has_pubmed_tag and not has_pubmed_prox:
            res.warnings.append("no PubMed field tags ([tiab], [MeSH Terms], etc.) found; confirm whether untagged Automatic Term Mapping is intended")

    elif db == "sciencedirect":
        total = res.counts.get("total_connectors", 0)
        if total > 8:
            res.errors.append(
                f"ScienceDirect allows at most 8 Boolean connectors per search field (found {total}); simplify or split into logged sub-queries"
            )
        if "*" in raw or "?" in raw:
            res.errors.append(
                "ScienceDirect does not support '*' or '?' wildcards; remove wildcards and rely on full terms and automatic lemmatisation"
            )
        if has_w_slash or has_pre_slash or has_near_slash or has_onear_slash or has_pubmed_prox:
            res.errors.append("ScienceDirect does not support proximity operators (W/n, PRE/n, NEAR/n, [tiab:~n])")
        if has_scopus_field or has_wos_field or has_pubmed_tag or has_proquest_field:
            res.errors.append("ScienceDirect advanced search uses its own field boxes rather than inline Scopus/WoS/PubMed/ProQuest field tags")

    elif db == "ebsco":
        if has_w_slash or has_pre_slash or has_near_slash or has_onear_slash or has_pubmed_prox:
            res.errors.append("EBSCOhost proximity uses Nn or Wn without a slash (e.g. N3, W2), not W/n or NEAR/n")
        if has_scopus_field or has_wos_field or has_pubmed_tag or has_proquest_field:
            res.errors.append("non-EBSCOhost field tag detected; use EBSCOhost codes such as TI, AB, SU, KW, DE or MH")

    elif db == "proquest":
        if has_w_slash or has_onear_slash or has_pubmed_prox:
            res.errors.append("ProQuest proximity uses NEAR/n (N/n) or PRE/n (P/n), not Scopus W/n or IEEE ONEAR/n")
        if has_scopus_field or has_wos_field or has_pubmed_tag:
            res.errors.append("non-ProQuest field tag detected; use ProQuest codes such as noft(...), ti(...), ab(...), su(...)")

    elif db == "ieee":
        if has_w_slash or has_pre_slash or has_pubmed_prox:
            res.errors.append("IEEE Xplore proximity uses NEAR/n or ONEAR/n, not Scopus W/n or PRE/n")
        if has_scopus_field or has_wos_field or has_pubmed_tag or has_proquest_field:
            res.errors.append('non-IEEE Xplore field tag detected; use Command Search fields such as "Document Title": or "Abstract":')
        short_trunc = re.findall(r"(?<![A-Za-z0-9_])([A-Za-z]{1,2})\*", raw)
        if short_trunc:
            res.errors.append(
                f"IEEE Xplore requires at least 3 characters before '*': {', '.join(s + '*' for s in short_trunc)}"
            )
        wc_count = len(re.findall(r"[A-Za-z0-9]*[\*\?][A-Za-z0-9]*", raw))
        if wc_count > 8:
            res.warnings.append(
                f"IEEE Xplore Command Search limits wildcard terms per query (found {wc_count}); verify in live search or split"
            )


def _format_syntax_report(res: SyntaxResult, label: str = "") -> str:
    header = f"[{label}] " if label else ""
    lines = [
        f"{header}Database: {res.database}",
        f"  Operators: AND={res.counts.get('AND', 0)}, OR={res.counts.get('OR', 0)}, "
        f"NOT={res.counts.get('NOT', 0)}, AND NOT={res.counts.get('AND NOT', 0)} "
        f"(total connectors: {res.counts.get('total_connectors', 0)})",
        f"  Top-level AND blocks: {res.and_blocks}",
    ]
    for err in res.errors:
        lines.append(f"  ERROR: {err}")
    for warn in res.warnings:
        lines.append(f"  WARN: {warn}")
    status = "PASS" if res.ok else "FAIL"
    lines.append(f"  Result: {status}")
    return "\n".join(lines)


def cmd_syntax(args: argparse.Namespace) -> int:
    items: list[tuple[str, str, str]] = []  # (label, db, query)
    if args.batch:
        ext = os.path.splitext(args.batch)[1].lower()
        if ext == ".json":
            data = json.load(open(args.batch, encoding="utf-8"))
            for idx, row in enumerate(data, 1):
                items.append((row.get("label") or f"row-{idx}", row.get("database", args.db), row.get("query", "")))
        else:
            with open(args.batch, encoding="utf-8-sig", newline="") as f:
                for idx, row in enumerate(csv.DictReader(f), 1):
                    low = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
                    q = low.get("query") or low.get("exact_query") or ""
                    db = low.get("database") or args.db
                    lbl = low.get("label") or low.get("id") or f"row-{idx}"
                    items.append((lbl, db, q))
    elif args.file:
        q = open(args.file, encoding="utf-8").read().strip()
        items.append((os.path.basename(args.file), args.db, q))
    elif args.query is not None:
        items.append(("", args.db, args.query))
    else:
        sys.exit("error: supply --query, --file or --batch")

    failed = False
    for label, db, query in items:
        res = check_syntax(query, db)
        print(_format_syntax_report(res, label=label))
        if not res.ok or (args.strict and res.warnings):
            failed = True
    return 1 if failed else 0


# --- Seed-paper recall checker ----------------------------------------------

def normalise_doi(doi: str) -> str:
    s = (doi or "").strip().lower()
    s = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", s)
    s = re.sub(r"^doi:\s*", "", s)
    return s.strip().rstrip(".")


def normalise_title(title: str) -> str:
    s = unicodedata.normalize("NFKD", title or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def _pick_col(row: dict[str, str], candidates: tuple[str, ...]) -> str:
    for c in candidates:
        if c in row and row[c].strip():
            return row[c].strip()
    return ""


def _read_records_csv(path: str) -> list[dict[str, str]]:
    recs: list[dict[str, str]] = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for idx, row in enumerate(csv.DictReader(f), 1):
            low = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
            title = _pick_col(low, ("title", "article title", "document title", "ti", "primary title"))
            doi = _pick_col(low, ("doi", "di", "electronic doi", "digital object identifier"))
            rec_id = _pick_col(low, ("id", "record_id", "seed_id", "eid", "ut", "pmid", "accession number")) or f"R{idx}"
            recs.append({"id": rec_id, "title": title, "doi": doi})
    return recs


def _read_records_ris(path: str) -> list[dict[str, str]]:
    recs: list[dict[str, str]] = []
    cur: dict[str, str] = {}
    idx = 0
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.rstrip("\r\n")
            m = re.match(r"^([A-Z0-9]{2})\s{1,2}-\s?(.*)$", line)
            if not m:
                continue
            tag, val = m.group(1), m.group(2).strip()
            if tag == "TY":
                cur = {}
            elif tag in ("TI", "T1") and "title" not in cur:
                cur["title"] = val
            elif tag == "DO" and "doi" not in cur:
                cur["doi"] = val
            elif tag in ("ID", "AN") and "id" not in cur:
                cur["id"] = val
            elif tag == "ER":
                idx += 1
                recs.append({
                    "id": cur.get("id") or f"RIS-{idx}",
                    "title": cur.get("title", ""),
                    "doi": cur.get("doi", ""),
                })
                cur = {}
    if cur:
        idx += 1
        recs.append({"id": cur.get("id") or f"RIS-{idx}", "title": cur.get("title", ""), "doi": cur.get("doi", "")})
    return recs


def load_export(path: str) -> list[dict[str, str]]:
    if os.path.splitext(path)[1].lower() == ".ris":
        return _read_records_ris(path)
    return _read_records_csv(path)


def cmd_seed_check(args: argparse.Namespace) -> int:
    seeds = _read_records_csv(args.seeds)
    if not seeds:
        sys.exit("error: no seed papers found in --seeds")
    results = load_export(args.results)

    by_doi: dict[str, dict[str, str]] = {}
    by_title: dict[str, dict[str, str]] = {}
    norm_results: list[tuple[dict[str, str], str, set[str]]] = []
    for r in results:
        nd = normalise_doi(r["doi"])
        nt = normalise_title(r["title"])
        if nd:
            by_doi.setdefault(nd, r)
        if nt:
            by_title.setdefault(nt, r)
            norm_results.append((r, nt, set(nt.split())))

    report_rows: list[dict[str, str]] = []
    found_exact = 0
    near_matches = 0
    missed = 0

    for s in seeds:
        s_doi = normalise_doi(s["doi"])
        s_title = normalise_title(s["title"])
        s_toks = set(s_title.split())
        match_status = "MISSED"
        match_type = ""
        matched_id = ""

        if s_doi and s_doi in by_doi:
            match_status = "FOUND"
            match_type = "doi"
            matched_id = by_doi[s_doi]["id"]
            found_exact += 1
        elif s_title and s_title in by_title:
            match_status = "FOUND"
            match_type = "title"
            matched_id = by_title[s_title]["id"]
            found_exact += 1
        elif len(s_toks) >= 4:
            best_score = 0.0
            best_rec = None
            for r, nt, r_toks in norm_results:
                if not r_toks:
                    continue
                inter = len(s_toks & r_toks)
                union = len(s_toks | r_toks)
                jaccard = inter / union if union else 0.0
                if len(s_title) >= 30 and (s_title in nt or nt in s_title):
                    jaccard = max(jaccard, 0.90)
                if jaccard > best_score:
                    best_score = jaccard
                    best_rec = r
            if best_rec is not None and best_score >= 0.85:
                match_status = "NEAR-MATCH"
                match_type = f"title-similarity({best_score:.2f})"
                matched_id = best_rec["id"]
                near_matches += 1
            else:
                missed += 1
        else:
            missed += 1

        report_rows.append({
            "seed_id": s["id"],
            "seed_title": s["title"],
            "seed_doi": s["doi"],
            "status": match_status,
            "match_type": match_type,
            "matched_record": matched_id,
        })

    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["seed_id", "seed_title", "seed_doi", "status", "match_type", "matched_record"])
            w.writeheader()
            w.writerows(report_rows)

    total = len(seeds)
    pct = (100.0 * found_exact / total) if total else 0.0
    print(f"Export records read: {len(results)}")
    print(f"Seed papers retrieved (exact): {found_exact} of {total} ({pct:.1f}%)")
    if near_matches:
        print(f"Near-matches (verify manually): {near_matches}")
    print(f"Missed seed papers: {missed}")
    for row in report_rows:
        tag = row["status"]
        detail = f" via {row['match_type']} ({row['matched_record']})" if row["match_type"] else ""
        print(f"  {tag:10s} {row['seed_id']}: {row['seed_title']}{detail}")

    if missed > 0 or near_matches > 0:
        print("Result: CHECK REQUIRED" if missed == 0 else "Result: FAIL")
        return 0 if args.allow_misses else 1
    print("Result: PASS")
    return 0


# --- PRISMA-S search log auditor --------------------------------------------

def _parse_md_table(path: str) -> list[dict[str, str]]:
    """Find and parse the PRISMA-S summary pipe table containing 'database' and 'status'."""
    lines = open(path, encoding="utf-8").read().splitlines()
    for i, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        headers = [c.strip().lower() for c in line.strip().strip("|").split("|")]
        if "database" in headers and "status" in headers:
            rows: list[dict[str, str]] = []
            j = i + 2  # skip separator row
            while j < len(lines) and lines[j].strip().startswith("|"):
                cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                if len(cells) < len(headers):
                    cells.extend([""] * (len(headers) - len(cells)))
                row = {}
                for h, val in zip(headers, cells):
                    # Strip enclosing markdown inline code ticks
                    if len(val) >= 2 and val.startswith("`") and val.endswith("`"):
                        val = val[1:-1].strip()
                    row[h] = val
                rows.append(row)
                j += 1
            return rows
    return []


def _load_log_rows(path: str) -> list[dict[str, str]]:
    if os.path.splitext(path)[1].lower() == ".md":
        return _parse_md_table(path)
    rows: list[dict[str, str]] = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rows.append({k.strip().lower(): (v or "").strip() for k, v in r.items() if k})
    return rows


def _is_iso_date(val: str) -> bool:
    try:
        dt.date.fromisoformat(val)
        return True
    except ValueError:
        return False


def cmd_log_check(args: argparse.Namespace) -> int:
    rows = _load_log_rows(args.log)
    if not rows:
        print("ERROR: no search-log rows found (expected CSV or Markdown table with 'database' and 'status' columns)")
        return 1

    errors: list[str] = []
    warnings: list[str] = []
    executed_count = 0
    planned_count = 0
    total_identified = 0

    for idx, row in enumerate(rows, 1):
        db_raw = row.get("database", "")
        status = row.get("status", "").lower()
        platform = row.get("interface_platform", "")
        search_date = row.get("search_date", "")
        exact_query = row.get("exact_query", "")
        limits = row.get("limits_filters", "")
        hits_raw = row.get("records_retrieved", "")
        seeds_raw = row.get("seeds_retrieved", "")

        label = f"row {idx} ({db_raw or 'unnamed'})"
        if not db_raw:
            errors.append(f"{label}: missing database name")
        if status not in ("planned", "executed"):
            errors.append(f"{label}: status must be 'planned' or 'executed' (got {status!r})")
            continue
        if not exact_query:
            errors.append(f"{label}: missing exact_query")

        sres = check_syntax(exact_query, db_raw) if exact_query else None

        if status == "planned":
            planned_count += 1
            msg = f"{label}: status is still 'planned' (do not report as executed)"
            if args.require_all_executed:
                errors.append(msg)
            else:
                warnings.append(msg)
            if hits_raw:
                errors.append(f"{label}: 'planned' row must not record records_retrieved ({hits_raw})")
            if sres and not sres.ok:
                for e in sres.errors:
                    warnings.append(f"{label} [planned syntax]: {e}")
        else:
            executed_count += 1
            if not platform:
                errors.append(f"{label}: executed row missing interface_platform")
            if not _is_iso_date(search_date):
                errors.append(f"{label}: executed row requires ISO search_date YYYY-MM-DD (got {search_date!r})")
            if not re.fullmatch(r"\d+", hits_raw):
                errors.append(f"{label}: executed row requires non-negative integer records_retrieved (got {hits_raw!r})")
            else:
                total_identified += int(hits_raw)
            if not limits:
                warnings.append(f"{label}: limits_filters is blank (write 'None' explicitly if no filters were applied)")
            if not seeds_raw:
                warnings.append(f"{label}: seeds_retrieved is blank (record seed-paper check outcome)")
            if sres and not sres.ok:
                for e in sres.errors:
                    errors.append(f"{label} [executed syntax]: {e}")

    print(f"Search rows checked: {len(rows)} (executed: {executed_count}, planned: {planned_count})")
    print(f"Total records identified across executed rows: {total_identified}")
    for e in errors:
        print(f"  ERROR: {e}")
    for w in warnings:
        print(f"  WARN: {w}")
    if errors:
        print("Result: FAIL")
        return 1
    print("Result: PASS")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Search-strategy syntax, seed-recall and PRISMA-S log checker.")
    sub = p.add_subparsers(dest="cmd", required=True)

    ps = sub.add_parser("syntax", help="Check Boolean search syntax and database-specific limits.")
    ps.add_argument("--db", default="generic", help=f"Target database ({', '.join(SUPPORTED_DBS)}).")
    ps.add_argument("--query", help="Search query string to check.")
    ps.add_argument("--file", help="Path to a text file containing one search query.")
    ps.add_argument("--batch", help="Path to a CSV or JSON file containing multiple queries (database, query[, label]).")
    ps.add_argument("--strict", action="store_true", help="Exit 1 on warnings as well as errors.")
    ps.set_defaults(func=cmd_syntax)

    pseed = sub.add_parser("seed-check", help="Check whether a CSV or RIS export retrieves all seed papers.")
    pseed.add_argument("--seeds", required=True, help="CSV of seed papers (id, title[, doi, authors, year]).")
    pseed.add_argument("--results", required=True, help="Database export file (.csv or .ris).")
    pseed.add_argument("--out", help="Optional CSV output path for per-seed match details.")
    pseed.add_argument("--allow-misses", action="store_true", help="Exit 0 even when seeds are missed (report only).")
    pseed.set_defaults(func=cmd_seed_check)

    plog = sub.add_parser("log-check", help="Audit a PRISMA-S search log (CSV or Markdown table).")
    plog.add_argument("--log", required=True, help="Path to PRISMA-S search log (.csv or .md).")
    plog.add_argument("--require-all-executed", action="store_true", help="Fail if any row is still marked 'planned'.")
    plog.set_defaults(func=cmd_log_check)

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
