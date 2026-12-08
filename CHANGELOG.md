# Changelog

## 0.2.0 (2026-12-08)

- Added standalone `full-text-screening` (`0.1.0`, agent-only): works from a folder of PDFs and eligibility criteria or from `title-abstract-screening` handoff files. Includes `scripts/fulltext.py` (`check-pdfs`, batch `pages`, `validate-fulltext` with `--pages-dir` and `--pdf-dir`, `reconcile` with Cohen's κ and `summary` for PRISMA 2020 counts and shared-evidence grouping), a six-PDF synthetic worked example (`examples/synthetic-full-text/`), unit tests, trigger eval prompts and user guide (`docs/full-text-screening.md`).
- Added standalone `search-strategy` (`0.1.0`, chat-first + agent route): review-type concept frameworks (PICO/PICOS, PCC, SPIDER, CIMO, PEO/SPICE), seed-paper pearl growing with `[UNVERIFIED]` controlled-vocabulary tagging, Bramer et al. (2018) database translation (Scopus, Web of Science, PubMed/MEDLINE, ScienceDirect 8-Boolean limit, EBSCOhost, ProQuest, IEEE Xplore), PRESS 2015 audit with optional blind second-session brief, PRISMA-S search log, `scripts/check_query.py` (`syntax`, `seed-check`, `log-check`), synthetic worked example (`examples/synthetic-search/`), unit tests, trigger evals, ChatGPT Project instructions (`chatgpt/search-strategy/`) and user guide (`docs/search-strategy.md`).
- Reorganised `chatgpt/` into per-skill subfolders (`chatgpt/title-abstract-screening/` and `chatgpt/search-strategy/`), updated `tools/build_release.py` to validate multi-skill metadata with independent per-skill versions and build claude.ai ZIPs for chat-viable skills (`title-abstract-screening`, `search-strategy`). `title-abstract-screening` remains at `0.1.0`.

## 0.1.0 (2026-12-02)

First public version. Criteria agreed on real records before screening, two independent blind AI reviewers, scripted checks of reviewer output, routing of every advance and disagreement to the researcher, a seeded check sample of agreed exclusions, a pause when the researcher repeatedly overrules both reviewers, PRISMA counts to "reports sought" and a methods log. Tested in claude.ai, Claude Code and ChatGPT; see `docs/testing-log.md`.
