---
name: search-strategy
description: "Design, translate, check and log a literature search strategy for a systematic, scoping or literature review: use when someone states a review question or attaches seed papers/exports and says 'build a search strategy', 'write Boolean search strings', 'translate this search to Scopus, Web of Science or PubMed', 'check my search syntax', 'PRESS-review my search', 'audit this search export' or 'create a PRISMA-S search log'. Works in plain chat (claude.ai, ChatGPT) or local agents. Covers concept frameworks (PICO/PICOS, PCC, SPIDER, CIMO, PEO/SPICE), autonomous candidate-seed research when web search is available, pearl growing, objective frequency analysis (Hausner et al., 2012), [UNVERIFIED] controlled-vocabulary tagging, Bramer et al. (2018) database translation, Python syntax/seed/export checks, PRESS 2015 QA and PRISMA-S logging. Not for title-abstract screening, full-text assessment, data extraction or peer-reviewing completed reviews."
license: Apache-2.0
compatibility: "Any chat or agent environment. Optional script needs Python 3.10+ (standard library only); without code execution the checks are done by hand."
metadata:
  version: "0.1.0"
---

# Search strategy

Take a review from a research question (with or without seed papers or a draft string) to reproducible, database-specific Boolean search strings that pass syntax and PRESS 2015 checks, avoid obvious acronym noise before execution, and are documented in a PRISMA-S search log. The assistant does the exploratory research, concept structuring, translation, auditing and logging so the researcher focuses on scope decisions, confirming benchmark papers and running the final database searches once.

The default setting is a chat: the researcher states a review question (optionally with seed papers, a prior review string or a pilot export) and asks to build or check a search strategy. Web search, interactive artefacts, Python scripts and an optional blind PRESS reviewer session are used when available, never required.

**Hard stops.**
1. **Never fabricate papers or controlled-vocabulary headings.** Do not invent benchmark papers, DOIs, abstracts or MeSH/Emtree/CINAHL/ERIC/PsycInfo headings from memory. Candidate seed papers proposed by the assistant must be verified via live web search or scholarly lookup in this session (with real URL/DOI and fetched title/abstract). Any controlled-vocabulary heading not copied verbatim from a seed paper's indexing record or verified directly against the official live thesaurus (recording the source URL and date) must be tagged `[UNVERIFIED — check database thesaurus]` and cannot be marked `executed`.
2. **Never report a planned search as executed.** Record search dates, interfaces, filters and hit counts only after the researcher runs the string and supplies the real figures.

## Before you start

1. **Local conventions.** If `references/local-conventions.md` exists in this skill folder, read it in full first and follow it where it is more specific than this file. Record that it was read. A public copy of the skill ships without it.
2. **Check what this environment can do**, and tell the researcher in two or three lines:
   - **Web search / scholarly lookup.** Can you search the web (and open scholarly metadata such as OpenAlex, Crossref or publisher pages) to find candidate benchmark papers, inspect prior reviews' search terms and verify live thesauri (such as the MeSH Browser)? When available, **do this exploratory legwork yourself** rather than sending the researcher off on exploratory database downloads. If offline, say so and use Path C to deliver a clean planned draft without claiming retrieval or seed recall was validated.
   - **Code.** Can you run Python? `scripts/check_query.py` uses only the Python standard library and makes no network calls, so it runs in a chat's code tool or local shell. If no code runs, say so, perform every syntax and log check by hand, and record `"Verification mode: manual checks by hand"` in the search log.
   - **Review surface & optional PRESS 2015.** State which single shortlist surface you will use (hosted interactive artefact, local standalone HTML file, or full abstracts in chat). Once draft strings pass syntax checking, briefly offer an optional **PRESS 2015** review (Peer Review of Electronic Search Strategies, [McGowan et al., 2016](https://doi.org/10.1016/j.jclinepi.2016.01.021) — a 6-domain checklist for catching search logic, synonym and filter gaps) via a quick self-audit or a fresh blind session on the **same** provider (`references/press-reviewer-brief.md`). Do not pitch PRESS as mandatory or recommended on turn 1 before the strings exist.
3. **Interaction defaults (one portable workflow for any single provider):**
   - **Use clickable question tools when offered, with light upfront intake.** Ask upfront (at most 1–3 focused questions) **only when genuine ambiguity in the research question prevents useful exploratory discovery**; state routine reversible defaults as editable rather than building a long intake form.
   - **Use the best single shortlist surface available (plain, minimal layout):** whenever the researcher needs to rate candidate seeds or inspect pilot records (up to 6–10 papers max, never an unshortlisted spreadsheet without abstracts), show **verbatim abstracts** where accessible — where platform or paywall limits allow only summaries, **label them explicitly as summaries** and link the source. Display your own assessment separately as read-only advice (`Likely seed` / `Borderline` + one-line reason), and **leave all interactive rating controls empty/unselected by default** (never preselect `Seed` or `Unsure`):
     1. **Hosted interactive artefact:** title, authors, year, DOI/URL, abstract (or labelled summary), keywords, unselected `Seed` / `Unsure` / `Not a seed` controls, and an explicit **"Done / Submit"** (or **"Copy my choices"**) completion signal.
     2. **Local standalone `.html` file** (local agents without hosted artefacts): write a plain HTML page in the output folder with abstracts (or labelled summaries), keywords, unselected one-click ratings and a **"Copy my choices"** button, and link it in chat.
     3. **Plain-chat fallback** (where neither hosted artefacts nor local HTML apply): show up to 6–8 candidates with IDs, DOIs, abstracts (or labelled summaries) and keywords directly in chat, using a **neutral format-only example** with no actual candidate IDs preapproved (e.g. `<ID> = Seed; <ID> = Unsure`).
4. Read `references/lessons.md` once. Each safeguard below answers a real failure mode from AI-assisted search development.

## Roles

- **Lead assistant**: you. Clarify scope via clickable questions, run autonomous exploratory literature/thesaurus checks when web search is available, present transparent concept tables and interactive paper shortlists, translate to target databases, run `scripts/check_query.py` (`syntax`, `seed-check`, `audit-export`, `log-check`) and the 6-domain PRESS 2015 audit, and maintain the PRISMA-S search log.
- **Optional blind PRESS reviewer**: a fresh chat or subagent given only `references/press-reviewer-brief.md`, the review question, eligibility scope and candidate search strings (without the drafting conversation) to catch blind spots.
- **Researcher**: confirms scope, concept blocks and any shortlisted seed papers; verifies any remaining `[UNVERIFIED]` thesaurus headings; executes the refined strings in institutional databases; returns hit counts/dates (and optional exports); and approves the final executed search log.

## Records and access

An attachment grants access to that attachment alone. Open a local folder, reference manager or connected service only when the researcher names it and authorises access. Never alter original exports or seed files. Write new iterations as versioned files (`name_v1`, `name_v2`) so earlier drafts remain traceable.

Keep two living records from the start:

1. **PRISMA-S search log** (`[review]-search-log_v1.md` and/or `[review]-search-log_v1.csv`, from `references/prisma-s-template.md`). Update it at the end of every stage with what was planned, tested, revised and finally executed, including the exact term-development method(s) used.
2. **Next action**: a line at the top of the search log (or the project's own status record) naming the current files, which databases are still `planned` vs `executed`, and what happens next.

## Stage 1. Review type, framework and scope

Read `references/frameworks.md` before structuring concepts.

1. **Light upfront intake:** ask at most **1–3 focused questions** (using clickable controls when offered) **only if genuine ambiguity in the research question prevents useful exploratory discovery**. State routine reversible defaults (review type if implied, date window, language, document types, recall vs precision posture) in two lines as editable rather than asking them upfront. If confirmed seed papers or a draft string have already been supplied, go straight to Path B; if target databases have not yet been named, collect them at the Stage 2 checkpoint alongside the shortlist and provisional Concept Table before Stage 3 translation.
2. Select the matching **concept framework** (`references/frameworks.md`): PICO/PICOS (interventions), **PCC** (JBI scoping reviews), **SPIDER** (qualitative/mixed), **CIMO** (management and organisational studies; Denyer & Tranfield, 2009), or PEO/SPICE. **Show this visibly in chat:** name the chosen framework, explain in one or two lines why it fits the review question, and show which facets become `AND` blocks and which are handled during screening.
3. **2–4 core `AND` blocks rule.** Map the question into **2 to 4 core conceptual blocks** joined with `AND`. Do not turn every facet (such as Outcome, Study Design, Population sub-label or Geography) into a mandatory `AND` block unless the researcher confirms the narrower scope — extra `AND` blocks silently collapse recall when abstracts omit secondary facets. Handle date, language and document-type bounds as database filters rather than text `AND` blocks wherever reliable, and document every filter in PRISMA-S.

## Stage 2. Term development and transparent concept table

Choose the entry path that fits what the researcher brings and what tools this environment has — **never force the researcher into multiple exploratory database download–upload rounds just to find seeds**:

- **Path A — Assistant-led exploratory scoping (starting from a question, with web search available).**
  1. Search scholarly sources online yourself to find **up to 6–10 real, verified candidate benchmark papers** (aiming for **at least 3–5** plausibly indexed, peer-reviewed candidates) spanning the review's scope, plus **1–2 published reviews** on related topics if available to inspect their search terms. Fetch open scholarly metadata (such as OpenAlex, Crossref or publisher pages) when web snippets omit abstracts; verify every title, authors, year, DOI/URL, abstract and keywords from live results and never invent a citation.
  2. **Pre-screen before shortlisting:** check each candidate against the agreed scope (using the abstract and open-access full text where accessible), **omit known exclusions** (such as studies clearly outside the target population, setting or framework), and **do not pad the shortlist to hit a fixed quota**. Prefer peer-reviewed records likely indexed in the target databases, transparently separating unresolved boundary cases and flagging preprints or unconfirmed database indexing explicitly. If fewer than 3 plausibly indexed candidates clearly qualify, state that shortfall plainly (never treat 1–2 weak or unverified links as adequate benchmark coverage) and ask whether the researcher wants to supply 2–3 seeds or proceed to a planned draft with benchmark recall marked inadequate/pending.
  3. **Stage 2 combined review gate (default):** present the shortlisted candidates on the environment's review surface (hosted artefact, local standalone `.html`, or plain-chat list — with unselected rating controls and read-only `Likely seed` / `Borderline` advice) **together with the visible provisional Concept Table in chat**, any missing **target database** choices, and **only** candidate-grounded scope boundaries (at most 1–3, never a quota) that materially affect search terms or wider eligibility. **Pause for one confirmation reply** before translating Stage 3 strings. *(Because these seeds are found independently of a draft database string, downstream seed-recall testing is non-circular.)* **Fast-track opt-out:** if the researcher explicitly asks to skip confirmation and draft strings immediately, deliver clearly labelled v1 `STATUS: PLANNED` strings in the same turn and note that seed confirmation is pending.
  4. Extract natural-language phrases, author keywords and indexing terms from the confirmed seeds and any inspected reviews (pearl growing + prior-review adaptation). **Never count `Unsure` or unrated items in the benchmark denominator**, and **never infer a review-wide exclusion rule from a single `Not a seed` rating without confirmation**.
- **Path B — Researcher-supplied seeds or existing string.**
  - If the researcher supplies 3–10 seed papers (titles/abstracts, DOIs, PDFs, CSV or RIS), extract their title phrases, abstract wording, author keywords and database index terms (pearl growing; JBI three-step approach), save `[review]-seeds_v1.csv`, and proceed straight to the Concept Table and Stage 3 translation.
  - If the researcher supplies an existing draft or published review string, preserve it as v0, map its terms into a concept table and proceed straight to gap analysis, translation and PRESS/syntax QA.
- **Path C — Offline / question-only fast build (no seeds and no web search).**
  - Build the concept table directly via structured conceptual expansion from the framework, labelling each term's source plainly (`review question`, `domain synonym`, `UK/US or hyphen variant`, `acronym/full form`). Do not invent seed papers and do not force a multi-export Scopus pilot loop; proceed straight to clean, checked `STATUS: PLANNED` strings and a PRISMA-S log ready for one live run, explicitly noting that retrieval and seed recall are unvalidated until live execution.

**For every path, display a transparent Concept Table visibly in chat** (with actual terms and rationale, even when local files are also saved) alongside the Path A shortlist or the translated strings:
- One row per core block showing: natural-language terms (synonyms, UK/US spelling variants, hyphenation, acronyms and full forms, careful truncation/proximity), controlled vocabulary, and **explicit source/rationale** for each term group.
- **Pre-run polysemous acronym check:** flag any bare 2–4 letter acronym (`TAM`, `AI`, `BIM`, `CLT`, `EV`, `ML`, `ERP`, etc.) *before* the researcher runs a search, and propose spelling it out or constraining it with proximity (for example `TAM W/5 (accept* OR adopt* OR intention* OR useful*)` in Scopus) unless it is unambiguous in the target database.
- **Controlled vocabulary:** if web search is available and PubMed or another open thesaurus is in scope, verify candidate headings directly against the official thesaurus (for example the NLM MeSH Browser) and record the verified heading, URL and check date; tag every unverified candidate `[UNVERIFIED — check database thesaurus]` in a dedicated verification list.

Confirm the provisional Concept Table, any missing target databases, and any material candidate-grounded scope boundaries in the Stage 2 checkpoint before Stage 3 translation.

## Stage 3. Canonical logic and database translation (Bramer et al., 2018)

Read `references/database-syntax.md` before translating.

1. **Write the canonical single-line logic** first: each concept block wrapped in parentheses with internal `OR` operators, and blocks joined by `AND`:
   `(Block A terms) AND (Block B terms) AND (Block C terms)`
   Avoid `NOT` for conceptual exclusions unless essential and tested, because `NOT` drops multi-topic papers that mention an excluded group alongside the target topic.
2. **Translate systematically into each target database** following Bramer et al. (2018):
   - Adapt field tags (`TITLE-ABS-KEY` in Scopus, `TS=` in Web of Science, `[tiab]`/`[ot]` + verified `[MeSH Terms]` in PubMed, `noft` in ProQuest, `TI`/`AB` in EBSCOhost, `"Document Title":`/`"Abstract":` in IEEE Xplore).
   - Adapt proximity syntax (`W/n`, `PRE/n` in Scopus; `NEAR/n` in WoS and ProQuest; `Nn`/`Wn` in EBSCOhost; `[tiab:~n]` in PubMed; `NEAR/n`/`ONEAR/n` in IEEE Xplore).
   - **Enforce ScienceDirect's hard limits:** maximum **8 Boolean connectors** per search field, no wildcards (`*` or `?`) and no proximity operators. When splitting into sub-queries, partition **one** concept block while keeping all other blocks identical so cross-block combinations are never silently dropped, and log every sub-query in PRISMA-S.
   - Present exact copy-pasteable strings in fenced code blocks **visibly in chat** (in addition to any saved `.md`/`.csv` files), labelled clearly as **`STATUS: PLANNED (not yet executed)`**, with exact post-search database filter instructions (language, document type, dates) kept separate from the text string.

## Stage 4. Syntax check, PRESS 2015 QA and live verification

Read `references/press-checklist.md` before auditing.

1. **Deterministic syntax & acronym check.** Run `scripts/check_query.py syntax --db <database> --query "<string>"` (or `--batch <queries.csv>`) on every translated string (or check every item by hand if Python cannot run, recording `"Verification mode: manual checks by hand"` in the log):
   - balanced parentheses, braces and straight double quotes (no curly quotes);
   - uppercase Boolean operators (`AND`, `OR`, `NOT` / Scopus `AND NOT`);
   - no mixed unparenthesised `AND` and `OR` at the same nesting level;
   - valid wildcards and truncation length for the target database;
   - database-specific proximity operators (no cross-database syntax leaks);
   - ScienceDirect's 8-Boolean-operator limit and no-wildcard rule;
   - zero `[UNVERIFIED` tags remaining before marking any string ready to run;
   - warnings on < 2 or > 4 top-level `AND` blocks and on **bare 2–4 letter acronyms** outside phrases or proximity.
   Fix every error and review every warning with the researcher before execution. If you also run an optional **offline title/abstract term-coverage check** against candidate abstracts in hand, label it explicitly as a pre-run text check — **not** measured database retrieval or recall — and flag phrasing gaps from `Unsure` papers as decisions for the researcher rather than silently widening the query.
2. **Optional PRESS 2015 review (`references/press-checklist.md`).** After the draft strings pass syntax checking, briefly explain what **PRESS 2015** is (Peer Review of Electronic Search Strategies, [McGowan et al., 2016](https://doi.org/10.1016/j.jclinepi.2016.01.021) — a 6-domain checklist covering research-question translation, Boolean/proximity operators, subject headings, text words, spelling/syntax and limits) and offer it as an **optional** check before execution:
   - a quick 6-domain self-audit table by the lead assistant, or
   - an independent blind PRESS review using `references/press-reviewer-brief.md` in a fresh/Temporary Chat or fresh subagent on the same provider (a second model family is optional where available, never required).
   If the researcher skips PRESS, proceed straight to live execution and record `"PRESS 2015 review: not run"` in the search log. If run, apply only revisions the researcher approves.
3. **Single live run + optional diagnostic checks.**
   - Have the researcher run the refined strings in each target database **once** (verifying any remaining `[UNVERIFIED]` thesaurus headings first) and return the execution date, hit counts before/after filters, and (optionally) the exported CSV or RIS files.
   - **Independent seed-paper recall check (when independent seeds exist):** run `scripts/check_query.py seed-check --seeds [review]-seeds_v1.csv --results <export.csv|export.ris>`. Do not treat seeds picked solely from the same export as an independent recall test (flag circularity plainly if that is all that is available). If an independent seed is missed, diagnose which block dropped it, refine, re-check syntax and log the iteration.
   - **Optional one-shot export diagnostic (objective / Hausner-style text-mining):** if hit counts look unexpectedly high, noisy or low and the researcher uploads a CSV or RIS export, run `scripts/check_query.py audit-export --results <export.csv|export.ris> [--watch-terms ACR1,ACR2]`. It reports document-type and language counts (catching forgotten database filters), top author keywords and title/abstract phrases (catching missing synonyms), and co-occurring noise around suspect acronyms. If human judgement is needed on boundary hits, show 6–8 sample records in an interactive artefact with full abstracts, tighten the string once, and log the revision.

## Stage 5. PRISMA-S search log and handoff

Read `references/prisma-s-template.md` before finalising.

1. **Populate the PRISMA-S search log** (`[review]-search-log_v1.md` and `[review]-search-log_v1.csv`, following [Rethlefsen et al., 2021](https://doi.org/10.1186/s13643-020-01542-z) — link this when first introducing PRISMA-S) covering: information sources and platforms/interfaces, term-development method(s) used (assistant-led web pearl growing, researcher-supplied pearl growing, prior-review adaptation, objective frequency analysis, conceptual expansion), exact copy-pasteable full search strategies per database, limits and restrictions (with rationale), filters used, search dates, hit counts per database, total records identified, seed-paper recall verification, PRESS peer-review record (or `"not run"`) and deduplication plan.
2. **Audit log completeness.** Run `scripts/check_query.py log-check --log [review]-search-log_v1.csv` (or `--log [review]-search-log_v1.md`). Put the **full verbatim query** in the `exact_query` column of the audited file; if the Markdown summary table uses a short pointer (such as `see §5`) to Section 5 for readability, store the full verbatim queries in the companion `[review]-search-log_v1.csv` and run `log-check` on the CSV (`log-check` warns on pointer/placeholder values in `planned` rows and rejects them in `executed` rows). Confirm that:
   - every `executed` row has an ISO search date, interface/platform, full verbatim `exact_query`, integer hit count, zero `[UNVERIFIED]` tags and a clean syntax check;
   - any database not yet run stays explicitly marked `planned` and listed under "Gaps to close before writing";
   - total identified records across executed databases equals the sum of database hit counts.
3. **List open reporting decisions before drafting prose:** whether pilot/exploratory iterations are reported in an appendix, how AI assistance in strategy development is disclosed (RAISE; Flemyng et al., 2025), and any unexecuted databases or unverified thesaurus items.
4. **Draft the search-strategy methods paragraph on request**, strictly from the verified PRISMA-S log (never inventing dates, hit counts, seed checks or thesaurus lookups).
5. **Optional handoff to downstream skills:**
   - For **`title-abstract-screening`**: pass the executed `[review]-search-log_v1.md` / `.csv` directly into Stage 1 ("Record the search as executed") alongside the exported database records.
   - For **`prisma-flow`**: pass the verified per-database and total `records_retrieved` counts as the "Records identified from databases" inputs.

## Completion

A stage is complete when its outputs exist, its syntax/seed/export/log checks pass (or manual checks are recorded), the PRISMA-S search log and next action are updated, and every remaining `planned` database or `[UNVERIFIED]` term is listed plainly. Stop at the stage the researcher asked for.
