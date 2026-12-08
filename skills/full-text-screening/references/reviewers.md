# Setting up independent full-text reviewers

Each full text needs two independent assessments under the same criteria. This skill is agent-only: the lead launches two isolated reviewer agents and verifies every output by script before reconciling.

## Inputs

Give each reviewer only:

- the filled-in brief (`references/brief-full-text.md`);
- the **blind criteria copy**: the frozen criteria with the screening procedure, named-record rulings and earlier decisions removed;
- the page-marked full-text files (`.txt`, created by `scripts/fulltext.py pages`) and, strictly for unreadable tables or figures, the read-only PDF path.

Neither reviewer may see the other's output, title-and-abstract screening files, reconciliation files, methods logs, status files or the criteria conversation.

## Starting them

- Launch two independent agents through whatever subagent or cross-provider delegation mechanism the environment provides. Prefer **two different model families** (for example Claude and GPT, or Claude and Gemini); otherwise two fresh isolated sessions of one model, disclosed in the methods log.
- Start on the cheapest model likely to read full papers accurately and pass the verbatim quotation checks; move up a tier for a rerun if it fails them. Record the exact model, model ID and reasoning effort used.
- **Batching.** Full texts are long. Split a reviewer's share across several fresh sessions on the identical brief if a single session risks context overflow or compaction; keep the batch boundaries identical for Reviewer 1 and Reviewer 2, and record each batch in the methods log.
- The lead must **never** fill in for a missing reviewer by assessing records itself.

## Checking blinding

A fresh session is not proof of blinding. Some agent platforms automatically inject workspace instructions, `AGENTS.md`, `CLAUDE.md` or user memory into every subagent.

1. Instruct each reviewer in its brief to ignore workspace instructions and to report any extra context it received.
2. Where transcripts exist, inspect what files the reviewer actually opened and whether any prior rulings or workspace context appeared.
3. If a reviewer received memory or workspace instructions that could contain the researcher's views or prior rulings, tell the researcher and offer a rerun in a clean session; if they decline, record the exposure as a limitation in the methods log.
4. If a reviewer opened a prior ruling, reconciliation file or the other reviewer's output, **reject and rerun** the affected work in a clean session.

## Accepting or rejecting output

Validate every reviewer CSV before accepting it with `scripts/fulltext.py validate-fulltext` (passing `--pages-dir` or `--pdf-dir`, `--map`, `--ids` and `--reasons`).

Reject the output, save it under a `-rejected` name, record the failed check in the methods log and rerun in a fresh session if:

- any ID is missing, repeated or unexpected;
- any `EXCLUDE` row lacks a valid exclusion reason, or a non-`EXCLUDE` row carries one;
- any quotation fails to match as one continuous verbatim passage on its cited PDF page (including ellipses, spliced fragments or wrong page numbers);
- the reviewer reports incomplete reading, or its transcript shows truncated text left unread or mid-pass context compaction;
- the reviewer opened files outside its brief.

Never patch a failed reviewer CSV by hand.
