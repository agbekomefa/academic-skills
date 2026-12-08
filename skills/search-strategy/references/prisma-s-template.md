# PRISMA-S search log (template)

Copy into `[review]-search-log_v1.md` (and keep matching structured rows in `[review]-search-log_v1.csv` if using `scripts/check_query.py log-check`). Based on **PRISMA-S** (Rethlefsen et al., 2021).

---

# [Review]: PRISMA-S search log

**Next action:** [which databases are still `planned`, whether seed testing is complete, and what happens next.]

Local conventions file read: [yes, path / none].
Verification mode: [`scripts/check_query.py` / manual checks by hand].

## 1. Review question and concept framework

- **Review type:** [systematic / scoping / rapid / literature review]
- **Review question:** [exact question]
- **Framework:** [PICO / PCC / SPIDER / CIMO / PEO / SPICE]
- **Core `AND` blocks (2–4):** [Block 1] `AND` [Block 2] `AND` [Block 3]
- **Target posture:** [high sensitivity / balanced / precision-focused]
- **Term-development method(s):** [assistant-led web pearl growing / researcher-supplied pearl growing / prior-review adaptation / objective frequency analysis (Hausner et al., 2012) / structured conceptual expansion]

## 2. Benchmark (seed) papers

File: `[review]-seeds_v1.csv` (`id,title,doi,authors,year`).

| Seed ID | Authors (Year) | Title | DOI | Database coverage note |
|---|---|---|---|---|
| S01 | | | | |

## 3. Concept table

| Block | Facet | Natural-language terms (synonyms, UK/US, truncation, proximity) | Controlled vocabulary (tag unverified headings `[UNVERIFIED]`) | Notes / exclusions |
|---|---|---|---|---|
| Block 1 | | | | |
| Block 2 | | | | |
| Block 3 | | | | |

### Controlled-vocabulary headings to verify in live thesaurus

| Database | Candidate heading | Verified by researcher? | Final verified heading / action |
|---|---|---|---|
| [e.g. PubMed] | `[term] [UNVERIFIED]` | [pending / verified YYYY-MM-DD / dropped] | |

## 4. Database search summary (PRISMA-S items 1–13)

*Keep every row explicitly `planned` until the researcher runs the search and supplies the actual date and hit count. Store the **full verbatim search string** in `exact_query` inside the file you audit with `scripts/check_query.py log-check`: either directly in the Markdown table below, or in the companion `[review]-search-log_v1.csv` (if you keep short pointers such as `see §5` in the Markdown summary table for readability, run `log-check` against the CSV). `log-check` warns on pointer/placeholder entries in `planned` rows and fails them in `executed` rows.*

| database | interface_platform | status | search_date | exact_query | limits_filters | records_retrieved | seeds_retrieved |
|---|---|---|---|---|---|---|---|
| scopus | Scopus (Elsevier) | planned | | `TITLE-ABS-KEY(...)` | None | | |
| wos | Web of Science Core Collection (Clarivate) | planned | | `TS=(...)` | None | | |

- **Total records identified across executed databases:** [sum once all executed; do not sum planned rows]
- **Other information sources (PRISMA-S items 2–6):** [registers, grey literature, organisation websites, backward/forward citation searching, author contact — or "None"]

## 5. Exact copy-pasteable search strings (PRISMA-S item 8)

Record each database's full, verbatim executed string (and every ScienceDirect sub-query if split) with its status clearly labelled.

### [Database 1 — Platform] — `STATUS: PLANNED` / `EXECUTED YYYY-MM-DD`
```text
[exact copy-pasteable string]
```
- **Limits and restrictions (PRISMA-S item 9):** [years, languages, document types, rationale]
- **Published search filters used (PRISMA-S item 10):** [none / cite validated filter and any modifications]
- **Syntax check (`check_query.py syntax`):** [PASS / FAIL, date]
- **Seed-paper check (`check_query.py seed-check`):** [X of Y retrieved; missed seeds and resolution]

## 6. Iteration and refinement log

| Version | Date | Database | Change made | Reason (e.g. missed seed S03, noise from acronym) | Effect on hits & seed recall |
|---|---|---|---|---|---|
| v1 | | | Initial translation | | |

## 7. Peer review of search strategy (PRISMA-S item 14)

- **Lead 6-domain PRESS 2015 audit:** [date, summary of revisions]
- **Independent blind PRESS 2015 review (optional):** [not run / model, date, context exposure check, domain ratings and revisions accepted or declined by researcher]

## 8. Deduplication and handoff (PRISMA-S items 15–16)

- **Export format and date:** [RIS / CSV / BibTeX]
- **Deduplication method:** [planned / executed — tool, rules, duplicates removed, unique records sent to screening]
- **Downstream handoff:** Ready for `title-abstract-screening` Stage 1 and `prisma-flow` identification counts.

## 9. Gaps to close before writing

- [List every `planned` database, `[UNVERIFIED]` heading, missed seed paper, or reporting decision still open.]

## Reference

- Rethlefsen, M. L., Kirtley, S., Waffenschmidt, S., Ayala, A. P., Moher, D., Page, M. J., & Koffel, J. B. (2021). PRISMA-S: an extension to the PRISMA Statement for Reporting Literature Searches in Systematic Reviews. *Systematic Reviews*, 10(1), 39. https://doi.org/10.1186/s13643-020-01542-z
