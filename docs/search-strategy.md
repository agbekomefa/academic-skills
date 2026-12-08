# Search strategy

A set of written instructions and a Python verification script that an AI assistant follows to take a review from a research question and known benchmark ("seed") papers to reproducible, database-specific Boolean search strings that pass syntax and PRESS 2015 checks, retrieve the benchmark papers in live testing, and are documented in a PRISMA-S search log.

Version 0.1.0 · Apache-2.0 licence · research use · chat-first (claude.ai, ChatGPT) and local agents (Claude Code, Codex)

[Install](#install) · [Try the example](#quick-start) · [Evidence and limits](#evidence-and-limits)

## What it does

A literature search determines the ceiling on what a systematic, scoping or literature review can find. This skill works **standalone** in plain web chat or a local agent, and hands its executed PRISMA-S search log straight into [`title-abstract-screening`](title-abstract-screening.md) and downstream PRISMA flow reporting.

The assistant first clarifies scope (defaulting to clickable question tools where available), matches the review type to an appropriate concept framework (PICO/PICOS, PCC for JBI scoping reviews, SPIDER for qualitative/mixed reviews, CIMO for management/organisational reviews, or PEO/SPICE) and scopes the query to **2–4 core `AND` blocks** so secondary facets do not silently collapse recall. Rather than sending the researcher on repeated exploratory database downloads when no seed papers exist yet, an assistant with web search locates **up to 6–10 real, verified candidate benchmark papers** (plus 1–2 published reviews) itself, pre-screens them against the agreed eligibility rules without padding to a fixed quota (omitting known exclusions and separating unresolved cases or indexing uncertainty), and presents them in an **interactive artefact** with full abstracts and keywords for 1-minute confirmation. It builds a transparent concept table (showing the source of every term), flags bare polysemous acronyms before execution, and translates the canonical Boolean logic across seven databases following Bramer et al. (2018).

Before any string is executed, `scripts/check_query.py` checks syntax, bare-acronym risks and database-specific rules deterministically, and the assistant offers an optional **PRESS 2015** six-domain check ([McGowan et al., 2016](https://doi.org/10.1016/j.jclinepi.2016.01.021) — either a quick self-audit table or an independent blind second-session review). After the researcher runs the refined searches once and returns hit counts or optional CSV/RIS exports, the script checks independent seed-paper retrieval (`seed-check`), runs optional Hausner-style term-frequency, filter and acronym-noise diagnostics (`audit-export`), and audits the completed **PRISMA-S** search log (`log-check`, [Rethlefsen et al., 2021](https://doi.org/10.1186/s13643-020-01542-z)).

## Key safeguards

- **Chat-first interactive defaults & assistant-led exploratory research.** Defaults to the platform's clickable question tool for scoping choices and compact 6–10 paper interactive artefacts (with full abstracts and keywords) for selecting benchmark papers. When web search is available, the assistant locates real candidate papers and checks open thesauri itself so the researcher runs institutional database searches once rather than bouncing back and forth.
- **No fabricated papers or controlled vocabulary.** Candidate papers proposed by the assistant must be verified via live search; any candidate MeSH, Emtree or CINAHL heading not copied from a seed record or verified directly against the official live thesaurus must carry `[UNVERIFIED — check database thesaurus]`, and `check_query.py` rejects any string carrying that tag from being marked ready or executed.
- **2–4 core `AND` blocks.** Prevents over-constraining searches by turning every letter of PICO, SPIDER or CIMO into a mandatory `AND` clause; moves dates, languages and document types to documented post-search database filters where reliable.
- **Database-specific syntax and pre-run acronym checks.** `check_query.py syntax` catches unbalanced parentheses, curly quotes, lowercase Boolean operators, mixed unparenthesised `AND`/`OR` precedence traps, bare 2–4 letter uppercase acronyms (such as unguarded `TAM` or `BIM`), Scopus bare `NOT`, Web of Science `< 3`-character and PubMed `< 4`-character truncation, PubMed `?`/`$` wildcards, cross-database proximity leaks (`W/n` vs `NEAR/n` vs `Nn` vs `[tiab:~n]`) and **ScienceDirect's hard 8-Boolean-connector limit and no-wildcard rule**.
- **Optional PRESS 2015 check (explained and linked).** Introduces PRESS 2015 ([McGowan et al., 2016](https://doi.org/10.1016/j.jclinepi.2016.01.021)) in plain language after the draft strings pass syntax checking, offering either a compact 6-domain self-audit or an independent blind peer review via `references/press-reviewer-brief.md` without forcing it on users who do not need it.
- **Non-circular seed checks and Hausner-style export diagnostics.** `check_query.py seed-check` matches independent seed DOIs and normalised titles against CSV or RIS exports, while `check_query.py audit-export` reports document-type/language filter leaks, top author keywords/phrases (Hausner et al., 2012) and acronym-only noise counts on any uploaded pilot export.
- **Planned vs executed separation (PRISMA-S).** Draft strings stay labelled `planned` until run by the researcher; `check_query.py log-check` verifies that every `executed` row in a CSV or Markdown PRISMA-S log has an ISO search date, platform, full verbatim `exact_query` (rejecting pointers or placeholders such as `"see below"` or `"see §5"` on executed rows and warning on planned rows; when a Markdown table links out for readability, validate the companion CSV), integer hit count, zero `[UNVERIFIED]` markers and clean database syntax.

## Who decides what

| The researcher | The assistant |
|---|---|
| Confirms review type, framework, 2–4 concept blocks and target databases | Proposes framework, extracts terms from seed papers and builds the concept table |
| Verifies any `[UNVERIFIED]` controlled-vocabulary headings in the live thesaurus | Translates canonical Boolean logic to each target database |
| Runs searches live, supplies hit counts/exports and approves iterations | Runs syntax, PRESS 2015, seed-recall and PRISMA-S log checks |
| Decides what the manuscript reports and discloses AI use | Maintains the PRISMA-S search log and drafts a methods paragraph on request |

## Install

**Claude Code.** Install the repository marketplace and plugin:

```
/plugin marketplace add agbekomefa/academic-skills
/plugin install academic-skills@academic-skills
```

Alternatively, copy [`skills/search-strategy`](../skills/search-strategy) into `~/.claude/skills/`.

**claude.ai** (plans that offer skills and code execution). Download the release ZIP (`search-strategy-0.1.0.zip`) and upload it under Customize, Skills. With code execution switched on, the assistant runs `scripts/check_query.py` itself; without it, the assistant performs each check by hand and records that in the search log.

**Codex.** Copy or link `skills/search-strategy` into `~/.agents/skills/`, or work inside a clone of this repository (which exposes it under `.agents/skills/search-strategy`).

**ChatGPT and other chats without skills.** Create a ChatGPT Project, paste [`chatgpt/search-strategy/project-instructions.md`](../chatgpt/search-strategy/project-instructions.md) into its instructions and upload [`chatgpt/search-strategy/press-reviewer-brief.md`](../chatgpt/search-strategy/press-reviewer-brief.md) and [`skills/search-strategy/scripts/check_query.py`](../skills/search-strategy/scripts/check_query.py) as project files. For an optional blind PRESS 2015 peer review, open a fresh Temporary Chat outside the Project and paste the filled-in brief.

To ensure the skill loads reliably, name it directly, for example: `"use the search-strategy skill to build Boolean search strings for my review question"`.

## Quick start

Try the worked synthetic example in [`examples/synthetic-search/`](../examples/synthetic-search/): five invented seed papers on commercial-building rainwater harvesting adoption, translated across seven databases (including a two-part ScienceDirect split within the 8-Boolean limit), a file of deliberately flawed queries (`queries-flawed.csv`), two test exports showing a missed seed in v1 (`S04`) resolved in v2 (RIS), and completed PRISMA-S logs in CSV and Markdown.

Attach `examples/synthetic-search/seeds.csv` and ask your assistant:

> "Use the search-strategy skill to build and check Scopus, Web of Science and ScienceDirect search strings for a scoping review on rainwater harvesting adoption in commercial buildings using these seed papers."

Or run `scripts/check_query.py` directly using the commands in [`examples/synthetic-search/README.md`](../examples/synthetic-search/README.md).

## What you get

- concept framework decision and confirmed 2–4 block concept table (with any candidate subject headings clearly tagged for live thesaurus verification);
- copy-pasteable, database-translated Boolean strings (with ScienceDirect sub-queries where needed);
- deterministic syntax check output (`check_query.py syntax`) and 6-domain PRESS 2015 audit (plus optional blind PRESS review);
- seed-paper retrieval report (`check_query.py seed-check`) and iteration log;
- audited **PRISMA-S** search log (`search-log_v1.md` / `.csv`) ready to hand off to `title-abstract-screening` and PRISMA flow reporting, plus an optional methods paragraph drafted strictly from the log.

## Data and privacy

Your review question, seed paper metadata and any uploaded test exports are sent to the AI provider running your chat or agent. `scripts/check_query.py` reads and writes local files only and makes no network calls. See [SECURITY.md](../SECURITY.md).

## Evidence and limits

Automated unit tests (`tests/test_search_strategy.py`, run across Linux, macOS and Windows on Python 3.10 and 3.13) verify syntax checks across all seven supported databases, precedence/wildcard/ScienceDirect limits, CSV/RIS seed matching and CSV/Markdown PRISMA-S log auditing. End-to-end verification runs are recorded in [the testing log](testing-log.md).

Deterministic syntax checking guarantees structural validity and catches common cross-database errors; it does **not** verify live database indexing, MeSH/Emtree thesaurus validity, or actual retrieval volume. The researcher must verify controlled-vocabulary headings in each live thesaurus and test the final strings against real benchmark papers before exporting records.

## Reporting guidance

Built around four methodological standards:

- **Bramer et al. (2018):** structured concept-table development and systematic multi-database translation (*Journal of the Medical Library Association*, 106(4), 531–541).
- **PRESS 2015 (McGowan et al., 2016):** six-domain peer review of electronic search strategies (*Journal of Clinical Epidemiology*, 75, 40–46).
- **PRISMA-S (Rethlefsen et al., 2021):** transparent reporting of literature searches in systematic reviews (*Systematic Reviews*, 10(1), 39).
- **RAISE (Flemyng et al., 2025):** Cochrane/Campbell/JBI/CEE recommendations for responsible, transparent AI assistance in evidence synthesis.

## How to cite

Cite the repository version you used as given in [CITATION.cff](../CITATION.cff), and note the skill name and version (`search-strategy 0.1.0`) alongside the AI model(s) used to assist strategy development and any blind PRESS review.
