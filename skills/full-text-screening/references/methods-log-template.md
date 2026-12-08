# Full-text methods log (template)

Use when running `full-text-screening` standalone. Copy into `[review]-methods-log_v1.md` and update at the end of every stage. (When continuing from `title-abstract-screening`, continue updating that review's existing methods log instead.)

---

# [Review]: full-text screening methods log

**Next action:** [what happens next; the exact file and stage where work stopped.]

- **Entry route:** [Standalone (PDF folder + criteria) / Companion handoff from `title-abstract-screening`]
- **Local conventions file read:** [yes, path / none]

The running record from which the full-text methodology section and PRISMA 2020 flow counts are written.

## Current PRISMA 2020 numbers

*(Mark pre-full-text rows "supplied by researcher" or "outside this skill's scope" when running standalone.)*

| Stage | Count | Source / note |
|---|---|---|
| Records identified (databases and registers) | | |
| Records removed before screening (duplicates / other) | | |
| Records screened (title and abstract) | | |
| Records excluded (title and abstract) | | |
| Reports sought for retrieval | | |
| Reports not retrieved (with reasons) | | |
| Reports assessed for eligibility (full text) | | |
| Reports excluded at full text, total | | |
| Reports excluded at full text, by reason | | [CODE n; CODE n; …] |
| Reports of included studies | | |
| Studies included in review (after grouping shared evidence) | | |

Arithmetic checked on [date] by `scripts/fulltext.py summary`: sought − not retrieved = assessed; assessed − excluded = included reports; exclusion counts by reason sum to total excluded.

## Stages

| Date (and local time with zone) | Stage | What was done, by whom (model, ID, effort) | Result and file |
|---|---|---|---|

## Retrieval and PDF verification

- **PDF check command and result:** [date, `check-pdfs` result, title matches, zero-text/OCR flags, preprint flags]
- **Reports not retrieved:** [ID, title/DOI, reason unavailable]

## Full-text reviewer details

One row per reviewer and batch.

| Batch | Reviewer | Model, ID, effort | Run (local time with zone) | Records | Quotations verified on cited page | Context exposure | Accepted or rejected |
|---|---|---|---|---|---|---|---|

## Reconciliation and agreement

- **Reconciliation file:** `[review]-fulltext-reconciliation_v1.csv` → v2 (after researcher decisions)
- **INCLUDE/UNSURE vs EXCLUDE:** raw agreement [%], Cohen's κ [value]
- **All three codes (INCLUDE / UNSURE / EXCLUDE):** raw agreement [%], Cohen's κ [value]
- **Tier counts:** disagreement [n], unsure [n], agreed-include [n], agreed-exclude [n] (reason mismatches on agreed exclusions: [n])

## Amendments and boundary rulings

[Dated criteria amendments, what triggered them, their scope and which records were reassessed.]

## Shared evidence (multiple reports of one study)

[List any `shared_evidence_group` clusters linking reports of the same project, sample or dataset so synthesis does not double-count independent studies.]

## Gaps and reporting choices to confirm before writing

[Which agreement figures to report; whether rejected runs are disclosed; how AI assistance is disclosed (RAISE / PRISMA 2020 item 8); protocol deviations; unconfirmed pre-full-text counts.]
