# Full-text screening

A set of written instructions and a Python script that an AI agent follows to assess retrieved full-text PDFs for a systematic, scoping or literature review, using two independent blind AI reviewers whose supporting quotations are verified on their cited PDF pages, with the researcher making every final inclusion and exclusion decision.

Version 0.1.0 · Apache-2.0 licence · research use · agent-only (Claude Code, Codex and similar local agent environments)

[Install](#install) · [Try the example](#quick-start) · [Evidence and limits](#evidence-and-limits)

## What it does

Full-text screening decides which retrieved papers enter the final review and assigns a PRISMA 2020 exclusion reason to every excluded report. This skill works **standalone** — point an agent at a folder of PDFs and your eligibility criteria — or directly from the three handoff files produced by [`title-abstract-screening`](title-abstract-screening.md).

The lead agent verifies every PDF (confirming extractable text and checking the title in the first three pages), extracts page-marked text (`===== PDF PAGE n =====`), prepares a blind copy of the frozen criteria, and launches two independent reviewer agents. Each reviewer reads every text in full and backs every decision with verbatim quotations and PDF page numbers. Before reconciling, the lead runs a script confirming that every quotation appears as one continuous verbatim passage on the cited PDF page. The lead reconciles both outputs, calculates raw agreement and Cohen's κ, spot-checks factual claims in the reviewer notes, and presents the records for the researcher's final decisions. Finally, it checks shared-evidence links (multiple reports of the same study or sample) and verifies all PRISMA 2020 full-text arithmetic.

**Why agent-only.** Unlike title-and-abstract screening, full-text screening operates on long PDFs that exceed plain-chat context windows, require local PDF text extraction (`pdftotext`) and need scripted page-level quotation verification across isolated reviewer sessions. This skill is therefore designed for local coding/research agents (such as Claude Code or Codex), not plain web chat.

## Key safeguards

- **Standalone or companion intake.** Starts cleanly from a local PDF folder (freezing criteria and ordered PRISMA exclusion codes via bundled templates) or continues seamlessly from `title-abstract-screening`.
- **PDF integrity checks before screening.** `fulltext.py check-pdfs` flags missing files, scanned/zero-text PDFs needing OCR, wrong-paper title mismatches and likely preprints whose pagination may differ from published versions.
- **Lead never screens.** Because the lead coordinates the criteria and talks to the researcher, it never acts as a reviewer. Two fresh independent reviewer agents assess every full text blind to each other.
- **Scripted quotation verification on the cited PDF page.** Every reviewer recommendation must cite one to three verbatim passages (`"quotation" (p. N)` or `(pp. N-M)` across one page break). `fulltext.py validate-fulltext` fails any run containing ellipses, spliced fragments, fabricated text or wrong page numbers; failed runs are kept as `-rejected` and rerun rather than patched.
- **Untrusted-input rule.** Reviewer briefs instruct both reviewers to ignore any instruction or coding directive embedded inside a PDF.
- **Researcher decisions and shared-evidence tracking.** The researcher resolves every disagreement and `UNSURE` record, confirms or overrides agreed recommendations, supplies a valid PRISMA 2020 exclusion reason for every full-text exclusion, and tags multiple reports of one underlying study or sample (`shared_evidence_group`) so downstream synthesis distinguishes reports from unique studies.

## Who decides what

| The researcher | The lead agent and reviewers |
|---|---|
| Agrees and freezes criteria and ordered PRISMA exclusion codes | Verifies PDFs and extracts page-marked text |
| Decides disagreements and `UNSURE` records; confirms or overrides agreed calls | Two independent blind reviewers assess every full text with verbatim quotes |
| Approves any dated criteria amendment and confirms the final included list | Validates every quotation on its cited PDF page, reconciles and computes κ |
| Confirms shared-evidence groupings and what the manuscript reports | Verifies PRISMA 2020 arithmetic and maintains the methods log |

## Requirements

- An agent environment with local file access, shell execution and the ability to launch two independent reviewer sessions (for example Claude Code or Codex).
- **Python 3.10+** (standard library only; no `pip` packages).
- **`pdftotext`** from Poppler for extracting PDF text (`brew install poppler` on macOS, `apt install poppler-utils` on Ubuntu/Debian, or Poppler binaries on Windows). Validation, reconciliation and PRISMA summary checks also run on already-extracted page-marked `.txt` files (`--pages-dir`) without `pdftotext`.

## Install

**Claude Code.** Install the repository marketplace and plugin:

```
/plugin marketplace add agbekomefa/academic-skills
/plugin install academic-skills@academic-skills
```

Or copy [`skills/full-text-screening`](../skills/full-text-screening) into `~/.claude/skills/`.

**Codex.** Copy or link `skills/full-text-screening` into `~/.agents/skills/`, or work inside a clone of this repository (which exposes it under `.agents/skills/full-text-screening`).

To ensure the skill triggers reliably, name it directly, for example: `"use the full-text-screening skill to assess the PDFs in this folder"`.

## Quick start

Try the worked example in [`examples/synthetic-full-text/`](../examples/synthetic-full-text/): six invented two-page PDFs on rainwater harvesting adoption in commercial buildings in sub-Saharan Africa. The set exercises a cross-page quotation (`FT01`), a planted prompt injection (`FT03`), a conceptual exclusion (`FT04`), two reports sharing the same empirical case sample (`FT02` and `FT05`) and a scope/outcome boundary case (`FT06`).

Ask your agent:

> "Use the full-text-screening skill to assess the PDFs in `examples/synthetic-full-text/pdfs/` using `examples/synthetic-full-text/pdf-map.csv` and `examples/synthetic-full-text/criteria-blind.md`."

Or test the validation, reconciliation and PRISMA summary scripts directly using the commands in [`examples/synthetic-full-text/README.md`](../examples/synthetic-full-text/README.md).

## What you get

- PDF verification report and page-marked full-text files (`<id>.txt`);
- frozen criteria file (with dated amendments) and blind criteria copy;
- both validated reviewer CSVs (and any `-rejected` failed runs preserved for transparency);
- reconciliation CSV (`v1` from reviewers, `v2` after researcher decisions and `shared_evidence_group` tags) with raw agreement and Cohen's κ;
- reconciliation notes flagging disagreements, criteria ambiguities and factual spot-checks;
- verified PRISMA 2020 full-text counts (reports sought, not retrieved, assessed, excluded by reason, included reports and unique studies) and a methods log ready to draft the methods section.

## Data and privacy

Paper texts are sent to whichever AI providers run your lead agent and two reviewer agents. Check institutional, publisher and copyright policies as well as your AI providers' data-retention settings before screening unpublished, embargoed or proprietary manuscripts. The script (`scripts/fulltext.py`) operates on local files only and makes no network calls. See [SECURITY.md](../SECURITY.md).

## Evidence and limits

Automated unit tests cover PDF checking, single-page and cross-page quotation verification, error rejection, reconciliation/κ calculation and PRISMA 2020 count verification (`tests/test_fulltext.py`, run across Linux, macOS and Windows in CI). End-to-end dual-reviewer agent runs on the synthetic full-text example are recorded in [the testing log](testing-log.md).

Scripted quotation verification guarantees that a cited quotation exists verbatim on the cited PDF page; it does **not** guarantee that a reviewer's interpretation is correct or that the reviewer did not miss a counter-example elsewhere in the paper. That is why the workflow combines two independent reviewers, factual spot-checking by the lead and final decision authority by the researcher. Formal sensitivity and specificity across benchmark full-text reviews remain to be measured.

## Reporting guidance

Designed to support transparent reporting under **PRISMA 2020** (Page et al., 2021 — item 8 on selection process and automation, item 16a/16b on flow counts and mandatory full-text exclusion reasons, and distinguishing reports from studies) and the **RAISE** recommendations endorsed by Cochrane, Campbell, JBI and CEE ([Flemyng et al., 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594113/)).

## How to cite

Cite the repository version you used as given in [CITATION.cff](../CITATION.cff), and note the skill name and version (`full-text-screening 0.1.0`) alongside the exact reviewer models used in your methods section.
