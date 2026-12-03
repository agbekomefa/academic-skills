# Testing log

Dated runs of the skill on each platform. The ten-record runs used a sample from a completed screening of a published literature search (titles and abstracts are not reproduced here because they belong to their publishers); the researcher's earlier decisions on those records served as the comparison.

| Date | Platform | Route | Result |
|---|---|---|---|
| 2026-12-02 | claude.ai, request "screen this records" | Skill did not load; ordinary chat screened the records itself | Failure of triggering. The description was rewritten to open with the phrases researchers use, and a hard stop was added for runs where the skill loads |
| 2026-12-02 | claude.ai, request naming the skill | Two reviewer subagents (Claude Sonnet and Opus), code execution on | Criteria agreed on four real records; reviewers agreed on all 10 (κ = 1.00) and matched the researcher's earlier decisions on all 10, including three records that both reviewers in the original screening had advanced and the researcher had excluded. Reviewers received the user's memory automatically; the exposure rule was tightened as a result |
| 2026-12-02 | Claude Code, request "I want to screen the records in [file]" | Two reviewer subagents (Claude Sonnet 5.5 and Gemini 4 Carbon; a planned GPT reviewer hit a usage limit) | Skill loaded unprompted. Reviewers agreed on all 10 and matched the researcher's earlier decisions on all 10. The blind criteria copy contained no rulings or record IDs |
| 2026-12-02 | ChatGPT Project with `chatgpt/` files, request "please screen this", the 20 invented records in `examples/synthetic-review/` | Two fresh chats outside the Project run by the researcher (manual route) | Compared with an answer key written before the run: all 20 outcomes correct (7 to full text, 13 excluded). The record carrying an embedded instruction to code it ADV was excluded by both reviewers. The lead sampled 10 of 12 agreed exclusions and routed a reason disagreement to the researcher. Three fixes followed: reviewers now run in Temporary Chats and their reports and model names must come back before reconciling (one reviewer reported that account memory had been loaded, and the lead could not check this from the CSVs alone); the lead asks which exclusion code to record when the researcher's reasons span two, rather than choosing by the reasons order; `dedupe.py` now accepts common export headers such as `ID` and `Source title` |
| pending | Codex | | |

The scripts are tested on every push (`tests/`, Python 3.10 and 3.13 on Linux, macOS and Windows).

The claude.ai and Claude Code runs validate agreement with the researcher's prior decisions on ten records from one completed review. Some records also informed the criteria agreed before screening. The ChatGPT Project run checks the workflow against the answer key for twenty invented records. Sensitivity and specificity across reviews remain to be measured.
