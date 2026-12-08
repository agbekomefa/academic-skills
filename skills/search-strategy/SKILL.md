---
name: search-strategy
description: "Design, translate, check and log a literature search strategy for a systematic, scoping or literature review: use when someone states a review question or attaches seed papers and says 'build a search strategy', 'write Boolean search strings', 'translate this search to Scopus, Web of Science or PubMed', 'check my search syntax', 'PRESS-review my search' or 'create a PRISMA-S search log'. Works in plain chat (claude.ai, ChatGPT) or local agents. Covers concept frameworks (PICO/PICOS, PCC, SPIDER, CIMO, PEO/SPICE), seed-paper pearl growing with [UNVERIFIED] controlled-vocabulary tagging, Bramer et al. (2018) database translation (Scopus, Web of Science, PubMed, ScienceDirect, EBSCOhost, ProQuest, IEEE Xplore), Python syntax and seed-hit checks, PRESS 2015 QA and a PRISMA-S search log. Not for screening titles/abstracts, assessing full texts, data extraction or peer-reviewing completed reviews."
license: Apache-2.0
compatibility: "Any chat or agent environment. Optional script needs Python 3.10+ (standard library only); without code execution the checks are done by hand."
metadata:
  version: "0.1.0"
---

# Search strategy

Take a review from a research question and known benchmark papers to reproducible, database-specific Boolean search strings that pass syntax and PRESS 2015 checks, retrieve the benchmark papers in live testing, and are documented in a PRISMA-S search log. The researcher approves the concept blocks, verifies controlled-vocabulary headings in the live database thesaurus, runs the searches and confirms the final strings. The assistant (you) structures, translates, audits and records.

The default setting is a chat: the researcher states a review question (optionally with seed papers or a protocol) and asks to build or check a search strategy. Local files, Python scripts and an optional blind PRESS reviewer session are used when available, never required.

**Hard stops.**
1. **Never fabricate controlled-vocabulary headings.** Do not invent MeSH, Emtree, CINAHL, ERIC or APA PsycInfo headings from memory as if they were verified. Any candidate controlled-vocabulary term that has not been verified against the live database thesaurus or copied verbatim from a seed paper's database indexing record must be tagged `[UNVERIFIED — check database thesaurus]` and cannot be marked `executed`.
2. **Never report a planned search as executed.** Record dates, interfaces, limits and hit counts only after the researcher runs the string and supplies the actual figures.

## Before you start

1. **Local conventions.** If `references/local-conventions.md` exists in this skill folder, read it in full first and follow it where it is more specific than this file. Record that it was read. A public copy of the skill ships without it.
2. **Check what this environment can do**, and tell the researcher in two or three lines:
   - **Code.** Can you run Python? `scripts/check_query.py` uses only the Python standard library and makes no network calls, so it runs in a chat's code tool or local shell. If no code runs, say so and perform the syntax, seed-hit and PRISMA-S checks by hand, recording that in the search log.
   - **Optional blind PRESS critique.** For formal systematic or scoping reviews, an independent PRESS 2015 peer review can be run in a fresh session or subagent using `references/press-reviewer-brief.md`. Tell the researcher this is recommended for formal reviews and optional for exploratory iterations.
3. Read `references/lessons.md` once. Each safeguard below answers a common failure mode in AI-assisted search design.

## Roles

- **Lead assistant**: you. Guide framework selection, extract terms from seed papers, build the concept table and canonical Boolean logic, translate to target databases, run `scripts/check_query.py` and the 6-domain PRESS 2015 audit, track seed-paper recall iterations and maintain the PRISMA-S search log.
- **Optional blind PRESS reviewer**: a fresh chat or subagent given only `references/press-reviewer-brief.md`, the review question, eligibility scope and the candidate search strings (without the drafting conversation) to catch blind spots.
- **Researcher**: confirms the review type, target databases and concept blocks; supplies seed papers; verifies any `[UNVERIFIED]` controlled-vocabulary terms in the live thesaurus; executes the strings in each database; returns hit counts and test exports; and approves the final executed search log.

## Records and access

An attachment grants access to that attachment alone. Open a local folder, reference manager or connected service only when the researcher names it and authorises access. Never alter original exports or seed files. Write new iterations as versioned files (`name_v1`, `name_v2`) so earlier drafts remain traceable.

Keep two living records from the start:

1. **PRISMA-S search log** (`[review]-search-log_v1.md` and/or `[review]-search-log_v1.csv`, from `references/prisma-s-template.md`). Update it at the end of every stage with what was planned, tested, revised and finally executed.
2. **Next action**: a line at the top of the search log (or the project's own status record) naming the current files, which databases are still `planned` vs `executed`, and what happens next.

## Stage 1. Review type, framework and scope

Read `references/frameworks.md` before structuring concepts.

1. Clarify the essentials (ask briefly only for what is missing):
   - **Review type:** systematic, scoping, rapid, integrative or narrative literature review.
   - **Review question** and any existing protocol or eligibility bounds (date window, language, document types, geographic or sector scope).
   - **Target databases and platforms** (for example Scopus, Web of Science Core Collection, PubMed/MEDLINE, ScienceDirect, EBSCOhost CINAHL/Business Source, ProQuest, IEEE Xplore, plus any grey literature or citation-chasing sources).
   - **Recall vs precision posture:** high sensitivity (systematic/scoping) or targeted precision (rapid/focused).
2. Select the matching **concept framework** (`references/frameworks.md`): PICO/PICOS (interventions), **PCC** (JBI scoping reviews), **SPIDER** (qualitative/mixed), **CIMO** (management and organisational studies; Denyer & Tranfield, 2009), or PEO/SPICE.
3. **2–4 core `AND` blocks rule.** Map the question into **2 to 4 core conceptual blocks** joined with `AND`. Do not turn every facet of the framework (such as Outcome, Study Design or Geography) into a mandatory `AND` block unless the researcher confirms the narrower scope — extra `AND` blocks silently collapse recall when titles and abstracts omit secondary facets. Handle date, language and document-type bounds as database filters rather than text `AND` blocks wherever reliable, and document every filter in PRISMA-S.
4. Confirm the framework, blocks and target databases with the researcher before expanding terms.

## Stage 2. Seed-paper pearl growing and concept table

Follow the **JBI three-step approach** and pearl growing before brainstorming abstractly:

1. **Gather 3–10 benchmark ("seed") papers.** Ask the researcher for known relevant papers (titles, abstracts, author keywords, DOIs, or RIS/CSV records — ideally 3 to 10 papers spanning the review's scope). If the researcher has none yet, run Step 1 of the JBI approach: propose a simple exploratory string for one primary database so the researcher can inspect top hits and nominate 3–10 seed papers before building the full strategy.
2. **Extract natural-language and indexing terms from the seed papers.** List the exact title phrases, abstract terms, author keywords and any supplied database index terms (MeSH, Emtree, etc.) found in the seeds. Record each seed in `[review]-seeds_v1.csv` (`id,title,doi,authors,year`).
3. **Build the concept table** (one row per concept block):
   - **Natural-language keywords:** synonyms, near-synonyms, broader/narrower phrases, UK/US spelling variants (`organisation`/`organization`, `behaviour`/`behavior`, `modelling`/`modeling`, `timber`/`lumber`), hyphenation variants (`decision-making`/`decision making`), acronyms and full forms.
   - **Truncation and proximity:** propose stem truncation (`*`) carefully (avoid over-truncating short roots such as `car*` or `com*`) and proximity operators where multi-word concepts vary in phrasing.
   - **Controlled vocabulary (subject headings):** include verified headings only when supplied directly from a seed's database record or confirmed by the researcher in the live thesaurus. Mark every suggested heading from general knowledge as `[UNVERIFIED — check database thesaurus]` and list it in a "Headings for researcher to verify" table with the exact thesaurus to check (for example MeSH Browser for PubMed).
4. **Confirm the concept table** with the researcher, noting any ambiguous terms (polysemous acronyms such as `AI`, `BIM`, `CLT`, `SME`) that may flood results and need spelling out or pairing with proximity.

## Stage 3. Canonical logic and database translation (Bramer et al., 2018)

Read `references/database-syntax.md` before translating.

1. **Write the canonical single-line logic** first: each concept block wrapped in parentheses with internal `OR` operators, and blocks joined by `AND`:
   `(Block A terms) AND (Block B terms) AND (Block C terms)`
   Avoid `NOT` for conceptual exclusions unless essential and tested, because `NOT` drops multi-topic papers that mention an excluded comparator alongside the target topic.
2. **Translate systematically into each target database** following Bramer et al. (2018):
   - Adapt field tags (`TITLE-ABS-KEY` in Scopus, `TS=` in Web of Science, `[tiab]` + `[MeSH Terms]` in PubMed, `noft` in ProQuest, `TI`/`AB` in EBSCOhost, `"Document Title":`/`"Abstract":` in IEEE Xplore).
   - Adapt proximity syntax (`W/n`, `PRE/n` in Scopus; `NEAR/n` in WoS and ProQuest; `Nn`/`Wn` in EBSCOhost; `[tiab:~n]` in PubMed; `NEAR/n`/`ONEAR/n` in IEEE Xplore).
   - **Enforce ScienceDirect's hard limits:** maximum **8 Boolean connectors** per search field, no wildcards (`*` or `?`) and no proximity operators. When a full strategy exceeds 8 connectors, either simplify to a high-recall core query or split into logged sub-queries whose exports are deduplicated together, and explain this explicitly to the researcher.
   - Preserve exact copy-pasteable strings in fenced code blocks, labelled clearly as **`STATUS: PLANNED (not yet executed)`**.

## Stage 4. Syntax check, PRESS 2015 QA and live seed-paper testing

Read `references/press-checklist.md` before auditing.

1. **Deterministic syntax check.** Run `scripts/check_query.py syntax --db <database> --query "<string>"` (or `--batch <queries.csv>`) on every translated string (or check every item by hand if code cannot run):
   - balanced parentheses, braces and straight double quotes (no curly quotes);
   - uppercase Boolean operators (`AND`, `OR`, `NOT` / Scopus `AND NOT`);
   - no mixed unparenthesised `AND` and `OR` at the same nesting level;
   - valid wildcards and truncation length for the target database;
   - database-specific proximity operators (no cross-database syntax leaks such as `W/n` in WoS or `NEAR/n` in Scopus);
   - ScienceDirect's 8-Boolean-operator limit and no-wildcard rule;
   - zero `[UNVERIFIED` tags remaining before marking any string ready to run;
   - warning if fewer than 2 or more than 4 top-level `AND` blocks.
   Fix every error and re-run until `PASS`.
2. **Mandatory 6-domain PRESS 2015 self-audit** (`references/press-checklist.md`, McGowan et al., 2016): inspect every translated string against all six PRESS elements — (1) translation of the research question, (2) Boolean and proximity operators, (3) subject headings, (4) text-word searching, (5) spelling, syntax and line numbers, and (6) limits and filters — and report any residual trade-offs plainly to the researcher.
3. **Optional blind PRESS 2015 peer review (recommended for formal systematic/scoping reviews).** Fill in `references/press-reviewer-brief.md` with the review question, scope and translated strings (omitting drafting rationale and researcher preferences) and run it in a fresh chat or subagent (preferring a second model family where available). Present its domain-by-domain findings to the researcher and apply only changes the researcher approves.
4. **Live seed-paper retrieval test and iteration.**
   - Have the researcher verify any `[UNVERIFIED]` controlled-vocabulary terms in the live thesaurus, run each planned string in its database, and return the hit counts plus a test export (CSV or RIS) or confirmation of which seed papers were retrieved.
   - Run `scripts/check_query.py seed-check --seeds [review]-seeds_v1.csv --results <export.csv|export.ris>` (or compare by hand if no export is uploaded).
   - **If any seed paper is missed:** inspect its title, abstract and database indexing terms to diagnose which `AND` block or filter dropped it. Propose targeted adjustments, re-run `syntax`, record the iteration in the search log, and re-test until all benchmark papers are retrieved (or the researcher documents why a specific seed lies outside that database's coverage).
   - **If hit counts are unmanageably high or unexpectedly low:** diagnose which block drives noise (for example an ambiguous acronym or overly broad stem) or collapses recall, test sensitivity/precision trade-offs transparently, and record the final approved strings.

## Stage 5. PRISMA-S search log and handoff

Read `references/prisma-s-template.md` before finalising.

1. **Populate the PRISMA-S search log** (`[review]-search-log_v1.md` and `[review]-search-log_v1.csv`) covering Rethlefsen et al. (2021) items: information sources and platforms/interfaces, exact copy-pasteable full search strategies per database, limits and restrictions (with rationale), filters used, search dates, hit counts per database, total records identified, seed-paper recall verification, peer-review (PRESS) record, and deduplication plan.
2. **Audit log completeness.** Run `scripts/check_query.py log-check --log [review]-search-log_v1.csv` (or `--log [review]-search-log_v1.md`). Confirm that:
   - every `executed` row has an ISO search date, interface/platform, integer hit count, zero `[UNVERIFIED]` tags and a clean syntax check;
   - any database not yet run stays explicitly marked `planned` and listed under "Gaps to close before writing";
   - total identified records across executed databases equals the sum of database hit counts.
3. **List open reporting decisions before drafting prose:** whether exploratory/pilot iterations or rejected strings are reported in an appendix, how AI assistance in strategy development is disclosed (RAISE; Flemyng et al., 2025), and any unexecuted databases or unverified thesaurus items.
4. **Draft the search-strategy methods paragraph on request**, strictly from the verified PRISMA-S log (never inventing dates, hit counts or thesaurus checks).
5. **Optional handoff to downstream skills:**
   - For **`title-abstract-screening`**: pass the executed `[review]-search-log_v1.md` / `.csv` directly into Stage 1 ("Record the search as executed") alongside the exported database records.
   - For **`prisma-flow`**: pass the verified per-database and total `records_retrieved` counts as the "Records identified from databases" inputs.

## Completion

A stage is complete when its outputs exist, its syntax/seed/log checks pass (or manual checks are recorded), the PRISMA-S search log and next action are updated, and every remaining `planned` database or `[UNVERIFIED]` term is listed plainly. Stop at the stage the researcher asked for.
