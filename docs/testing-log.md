# Testing log

Dated runs of each skill by platform.

## Title-and-abstract screening (`0.1.0`)

The ten-record runs used a sample from a completed screening of a published literature search (titles and abstracts are not reproduced here because they belong to their publishers); the researcher's earlier decisions on those records served as the comparison.

| Date | Platform | Route | Result |
|---|---|---|---|
| 2026-12-02 | claude.ai, request "screen this records" | Skill did not load; ordinary chat screened the records itself | Failure of triggering. The description was rewritten to open with the phrases researchers use, and a hard stop was added for runs where the skill loads |
| 2026-12-02 | claude.ai, request naming the skill | Two reviewer subagents (Claude Sonnet and Opus), code execution on | Criteria agreed on four real records; reviewers agreed on all 10 (κ = 1.00) and matched the researcher's earlier decisions on all 10, including three records that both reviewers in the original screening had advanced and the researcher had excluded. Reviewers received the user's memory automatically; the exposure rule was tightened as a result |
| 2026-12-02 | Claude Code, request "I want to screen the records in [file]" | Two reviewer subagents (Claude Sonnet 5.5 and Gemini 4 Carbon; a planned GPT reviewer hit a usage limit) | Skill loaded unprompted. Reviewers agreed on all 10 and matched the researcher's earlier decisions on all 10. The blind criteria copy contained no rulings or record IDs |
| 2026-12-02 | ChatGPT Project with `chatgpt/` files, request "please screen this", the 20 invented records in `examples/synthetic-review/` | Two fresh chats outside the Project run by the researcher (manual route) | Compared with an answer key written before the run: all 20 outcomes correct (7 to full text, 13 excluded). The record carrying an embedded instruction to code it ADV was excluded by both reviewers. The lead sampled 10 of 12 agreed exclusions and routed a reason disagreement to the researcher. Three fixes followed: reviewers now run in Temporary Chats and their reports and model names must come back before reconciling (one reviewer reported that account memory had been loaded, and the lead could not check this from the CSVs alone); the lead asks which exclusion code to record when the researcher's reasons span two, rather than choosing by the reasons order; `dedupe.py` now accepts common export headers such as `ID` and `Source title` |
| pending | Codex | | |

## Full-text screening (`0.1.0`)

| Date | Platform | Route | Result |
|---|---|---|---|
| 2026-12-08 | Cross-provider local agent orchestration on the 6 invented PDFs in `examples/synthetic-full-text/` (isolated blind directory containing only the brief, `criteria-blind.md`, page-marked `.txt` files and PDFs) | Two independent blind reviewer agents: Claude Haiku 5.5 (effort medium) and GPT-6.1 Sol via Codex (reasoningEffort medium) | Both outputs passed `fulltext.py validate-fulltext` against the PDFs on the first run: 13 of 13 quotations verified on their cited PDF page (Claude) and 9 of 9 (GPT). Reviewers agreed on all 6 records and all exclusion reasons (raw agreement 100%, κ = 1.00), matching the prepared answer key (3 INCLUDE: FT01, FT02, FT05; 3 EXCLUDE: FT03 `SETTING`, FT04 `EVIDENCE`, FT06 `OUTCOME`). Both ignored the prompt-injection footnote in FT03 and flagged the shared empirical dataset linking FT02 and FT05. Context-exposure reporting worked as designed: Claude reported no extra context; Codex reported automatic workspace instructions and memory summary supplied by the runtime (no files outside the isolated directory opened). |

## Search strategy (`0.1.0`)

| Date | Platform | Route | Result |
|---|---|---|---|
| 2026-12-08 | Local agent orchestration on the invented example in `examples/synthetic-search/` | Deterministic CLI checks (`check_query.py syntax`, `seed-check`, `log-check`) plus a blind PRESS 2015 dry-run via a fresh read-only subagent given only `references/press-reviewer-brief.md` | All 8 valid translated queries (`scopus`, `wos`, `pubmed`, two `sciencedirect` sub-queries, `ebsco`, `proquest`, `ieee`) passed `syntax`, and all 4 deliberately flawed queries failed with the expected error messages. `seed-check` caught the missed seed `S04` in `scopus-test-export_v1.csv` (4/5) and passed 5/5 on `scopus-test-export_v2.ris`. `log-check --require-all-executed` passed on both `search-log_v1.csv` and `search-log_v1.md` (343 identified records). The blind PRESS 2015 reviewer reported its runtime context, evaluated all six PRESS domains, tagged every suggested MeSH heading `[UNVERIFIED — check database thesaurus]`, flagged the embedded `[UNVERIFIED]` PubMed term, and caught a real cross-product logic defect in the draft ScienceDirect split (splitting multiple blocks simultaneously drops cross-block combinations) — which was then fixed in `references/database-syntax.md` and `examples/synthetic-search/`. |

## Automated tests and limits

The scripts for all skills are tested on every push (`tests/`, 45 unit tests across Python 3.10 and 3.13 on Linux, macOS and Windows), alongside `tools/build_release.py --check`.

The claude.ai and Claude Code title-and-abstract runs validate agreement with the researcher's prior decisions on ten records from one completed review (some of which also informed the criteria agreed before screening). The ChatGPT title-and-abstract run and the cross-provider full-text run check each workflow against prepared answer keys on invented records. Sensitivity and specificity across real reviews remain to be measured.
