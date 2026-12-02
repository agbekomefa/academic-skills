# Testing log

Dated runs of the skill on each platform. The ten-record runs used a sample from a completed screening of a published literature search (titles and abstracts are not reproduced here because they belong to their publishers); the researcher's earlier decisions on those records served as the comparison.

| Date | Platform | Route | Result |
|---|---|---|---|
| 2026-12-02 | claude.ai, request "screen this records" | Skill did not load; ordinary chat screened the records itself | Failure of triggering. The description was rewritten to open with the phrases researchers use, and a hard stop was added for runs where the skill loads |
| 2026-12-02 | claude.ai, request naming the skill | Two reviewer subagents (Claude Sonnet and Opus), code execution on | Criteria agreed on four real records; reviewers agreed on all 10 (κ = 1.00) and matched the researcher's earlier decisions on all 10, including three records that both reviewers in the original screening had advanced and the researcher had excluded. Reviewers received the user's memory automatically; the exposure rule was tightened as a result |
| 2026-12-02 | Claude Code, request "I want to screen the records in [file]" | Two reviewer subagents (Claude Sonnet 5.5 and Gemini 4 Carbon; a planned GPT reviewer hit a usage limit) | Skill loaded unprompted. Reviewers agreed on all 10 and matched the researcher's earlier decisions on all 10. The blind criteria copy contained no rulings or record IDs |
| pending | ChatGPT Project with `chatgpt/` files | Two fresh chats run by the researcher | |
| pending | Codex | | |

The scripts are tested on every push (`tests/`, Python 3.9 and 3.13 on Linux, macOS and Windows).

No accuracy study of this skill against human screening has been carried out. The runs above show that the workflow behaves as designed on a small sample; they do not estimate sensitivity or specificity.
