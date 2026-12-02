---
name: title-abstract-screening
description: "Screen records, titles and abstracts for a review: use when someone attaches a CSV, Excel file or search export and says 'screen these records', 'screen this spreadsheet' or 'which of these papers should I include'. Runs title-and-abstract screening for a systematic, scoping or literature review with AI assistance, from an attached spreadsheet or exported search results to a confirmed list of records for full-text retrieval: deduplication, criteria agreed on real records, two independent blind AI screens, reconciliation, the researcher's decisions, PRISMA counts to 'reports sought' and a methods paragraph. Works in a plain chat. Use when the researcher asks to screen records, titles or abstracts, agree or pilot screening criteria, deduplicate search results, run or rerun a title-and-abstract reviewer, reconcile title-and-abstract screens or report this stage. Not for retrieving or assessing full texts, data extraction or synthesis, or for peer-reviewing someone else's review."
license: Apache-2.0
compatibility: "Any chat or agent environment. Optional scripts need Python 3.10+ (standard library only); without code execution the checks are done by hand."
metadata:
  version: "0.1.0"
---

# Title-and-abstract screening

Take a review from search results to a confirmed list of records to retrieve, with every decision traceable and every AI step reportable. The researcher makes all eligibility decisions. AI reviewers recommend. The lead agent (you) coordinates, checks and records.

The default setting is a chat: the researcher attaches a CSV or Excel file and says "screen these records". A project folder, reviewer agents and code are used when available, never required.

**Hard stop.** Do not give any screening decision on any record until two independent reviewers are arranged (agents you start, or two fresh chats the researcher runs). If you are about to screen the records yourself, stop and say why.

## Before you start

1. **Local conventions.** If `references/local-conventions.md` exists in this skill folder, read it in full first and follow it where it is more specific than this file. Record that it was read. A public copy of the skill ships without it.
2. **Check what this environment can do**, and tell the researcher in two or three lines:
   - **Independent reviewers.** Can you start fresh, independent agents? If not, use the manual route in `references/reviewers.md`: the researcher runs two briefs in two fresh chats. **Never screen the records yourself in place of a reviewer.**
   - **Code.** Can you run Python? `scripts/screen.py` and `scripts/dedupe.py` use only the standard library, so they run in a chat's code tool. If no code runs, say so and do the checks by hand, recording that in the methods log: sort by DOI and by title to find duplicates; keep records as a CSV instead of JSONL; check each output's IDs, codes and abstract endings record by record; compute raw agreement and κ in a spreadsheet (κ = (pₒ − pₑ) / (1 − pₑ)); draw the check sample systematically (sort agreed exclusions by ID, take every k-th from a starting point the researcher picks, and record both); and count overrides by hand.
   - **Decisions.** How will the researcher's decisions come back to you: a connected page you can read, an uploaded file, or chat? See `references/adjudication.md`.
3. Read `references/lessons.md` once. Each safeguard below answers a failure in an earlier review.

## Roles

- **Lead**: you. Prepare inputs, write briefs, start or hand out reviewers, check and reconcile their work, present decisions and keep the records. **You never act as a screening reviewer**: you helped draft the criteria and know the researcher's views, so your codes would not be independent.
- **Reviewers**: two independent agents or chats, each blind to the other and to everything except its brief, the blind criteria copy and the records. Prefer different model families where available; otherwise two fresh sessions, disclosed. See `references/reviewers.md`.
- **Researcher**: agrees the criteria, decides every routed record, approves amendments and decides what the paper reports.

## Records and access

An attachment grants access to that attachment alone. Open a device folder, reference manager, Downloads or connected service only when the researcher names it and authorises access. The same limits apply to every reviewer.

For a spreadsheet, check sheet names and headings and map ID, title, abstract and metadata; ask if two sheets or columns could plausibly hold the records. Keep IDs as text (leading zeros intact) and abstracts complete. Ask whether the set has already been deduplicated. If IDs are missing or repeated, assign stable screening IDs and keep the originals and source rows. Work on a copy. Return files in the chat; when the chat cannot keep progress across sessions, give the researcher a downloadable checkpoint to reattach.

In a folder, use one stable record ID throughout (preferably the reference manager's record number), never edit originals without instruction, and write each stage as a new version of a file, so v1 keeps the pre-decision state.

Keep two living records from the start:

1. **Methods log** (`[review]-methods-log_v1.md`, from `references/methods-log-template.md`). Update it at the end of every stage: when, what, by whom (model, model ID, reasoning effort, run times), numbers and links to record-level files.
2. **Next action**: a line at the top of the methods log (or the project's own status record) naming the current files, the exact file and record where work stopped, and what happens next. Update it after each stage and at any pause.

## Stage 1. Record the search as executed

Ask for: databases, fields, the exact string, filters, date and time, hits per database, and saved searches or exports. Record only what was run. A planned string is never reported as executed; list anything unconfirmed under "Gaps to close before writing". If the researcher only has the records file, record that and carry on.

## Stage 2. Deduplicate and build the records file

1. Note any duplicate removal already done (by whom, count, which copy was kept).
2. Run `scripts/dedupe.py` on the records (`id`, `database`, `first_author` or `authors`, `year`, `type`, `title`, `source`, `doi`, `abstract`). It matches DOIs ignoring case, and normalised titles.
3. Check every title-only match by hand against authors, venue and pages. Keep one copy per pair by a stated rule. Note metadata errors.
4. Write `[review]-records-deduplication_v1.md` (identification numbers, method, final list) and `[review]-screening-records_v1.jsonl`, one record per line with the **complete abstract**. List records without an abstract. Flag years and types outside the planned filters for the criteria to settle.

## Stage 3. Agree the criteria on real records

Read `references/calibration.md` in full before starting this stage. The steps, for orientation:

1. Read any protocol and carry its decisions forward. Ask about the open choices (language, dates, evidence and publication types, mixed samples, the outcome, context lists) with the platform's clickable question tool where available.
2. Show the researcher the review question, the full provisional criteria and a handful of contrasting real records: **original title and complete abstract**, no summary, with Advance / Uncertain / Exclude. The researcher judges first; follow up only where an answer changes a rule.
3. Pilot the revised rules with two independent reviewers on a fresh small batch, while the researcher judges the same batch blind. Compare all three, including where the reviewers agree with each other and not with the researcher.
4. Agree the reasons order, the missing-information rule and the check rate. Freeze the criteria (from `references/criteria-template.md`) with a dated approval. Keep each researcher ruling as a **locked ruling** by record ID (`id,decision,reason,note`), or label it a calibration example if the researcher was only testing a provisional rule.

A change after screening starts is a dated amendment stating its scope and which records are rescreened. If a criterion is clarified while a screen is running, stop the screen and restart it on the amended file.

## Stage 4. Two blind screens

1. Fill in `references/brief-title-abstract.md` once. Both reviewers get the identical brief apart from reviewer number and output name, plus the **blind criteria copy** (no screening procedure, no rulings on named records).
2. Start the two reviewers, or hand the briefs to the researcher for the manual route (`references/reviewers.md`). Check what context each reviewer actually received.
3. **Verify before accepting.** Run `scripts/screen.py validate` on each output (or check by hand): one row per ID, valid codes, a reason exactly when `EX`, and `abstract_end` matching the true last words of each abstract. Where a transcript exists, confirm the reviewer opened nothing outside its brief. Rerun a failed output rather than patching it; keep it under a `-rejected` name and record why.
4. Record in the methods log: model and ID, effort, route (agent or manual chat), start and finish times, counts by code and reason, and any context exposure.

## Stage 5. Reconcile and route

Run `scripts/screen.py reconcile`, passing locked rulings with `--locked`. It reports raw agreement and Cohen's κ on "advance or uncertain" against the rest, also without the locked calibration records (they shaped the criteria, so report both), and assigns tiers:

| Tier | Records | Who decides |
|---|---|---|
| Locked | Researcher rulings from calibration | Already decided; shown, reopenable on request |
| Corpus | Both `ADV`, both `UNC`, or any split involving `ADV` or `UNC` | Researcher, every record |
| Disagreement | All other code splits | Researcher, every record |
| Context | Agreed context codes | Researcher if context lists are kept; otherwise excluded |
| Check | Random sample of agreed `EX`: 10% rounded up, **at least 10** (all if fewer), recorded seed | Researcher, every record |
| Auto | All other agreed `EX` | Excluded without review |

Agree any other rate or floor before screening. Show the researcher the denominator, rule, sample size and seed. Write `[review]-screening-reconciliation_v1.csv` and record agreement, tier counts and seed. The check is a check, not a guarantee; the methods log says so.

## Stage 6. Researcher decisions

Read `references/adjudication.md` in full before starting this stage. The steps, for orientation:

1. Agree the format: a connected page, an uploaded file, Excel, standalone HTML or chat. For a page or file, first confirm you can read a test decision back by ID. Reuse it through final confirmation.
2. Open on the records that need a decision, with every record reachable, including locked rulings and auto exclusions.
3. **Pause on a pattern.** After the first ten or so decisions on records both reviewers coded `ADV`, and again at the end, write the decisions so far into an interim copy of the reconciliation file and run `scripts/screen.py overrides` on it. If the researcher repeatedly excludes records both reviewers advanced, or overturns any sampled exclusion, stop. State the distinction in plain words, ask the researcher to confirm it, find the other records it affects, and propose a dated amendment. Affected records are rescreened under it, not patched one by one.
4. Read back every decision. `UNC` is a decision (full text, with its question); a blank is unanswered and stays pending; never infer approval from silence. Write reconciliation v2 (`researcher_decision`, `researcher_reason`, `researcher_note`, `title_abstract_outcome`) and check that only those columns changed.

If a reviewer is rerun after adjudication, keep the researcher's decisions and route only records whose tier changes.

## Stage 7. Hand over

1. Present the **complete list of records going to full text** for explicit confirmation, each `UNC` with its question.
2. Update the PRISMA table at the top of the methods log and check it: identified − duplicates = screened; screened − excluded = sought. A reason is not required for title-and-abstract exclusions under PRISMA 2020.
3. Before drafting anything for the paper, list what the researcher must decide: which agreement figures to report, whether superseded or rejected runs are mentioned, how AI use is disclosed, deviations from the protocol, and the "Gaps to close before writing".
4. On request, draft the methods paragraph for this stage from the methods log alone: search as executed, deduplication, criteria and amendments, the two independent AI screeners (models, route, blinding, agreement), the human decision rule, routing and the random check, and that the researcher's decisions are final.
5. Hand over three files, the inputs to full-text assessment: reconciliation v2 (records to retrieve have `title_abstract_outcome` = `full text`; each `UNC` record's question is in `researcher_note`; `doi` is carried from the records file), the criteria file with its amendments and locked rulings, and the methods log. If confirmation changes any decision, write reconciliation v3 first and hand that over.

## Completion

A stage is complete when its files exist, its checks pass, the methods log and next action are updated, and anything pending is listed as pending. Report each stage's numbers and any failed check plainly. Stop at the stage the researcher asked for.
