# Researcher adjudication at full text

The researcher makes every final inclusion and exclusion decision. Because full-text sets are smaller than title-and-abstract sets and PRISMA 2020 requires a reason for every full-text exclusion, every record must be reachable for the researcher to decide or confirm.

## Choosing the decision format

Offer the simplest format that lets the researcher review full-text evidence cleanly and return exact decisions by ID:

| Format | Best when | How decisions return |
|---|---|---|
| Interactive HTML page | More than ~10 papers, or the researcher wants side-by-side reviewer quotes with filters | Saves/exports JSON or CSV mapped by stable ID; test saving and reading one decision back before handing over. |
| Spreadsheet (CSV / Excel) | Researcher prefers working in Excel alongside their PDF folder | Researcher fills `researcher_decision`, `researcher_reason`, `researcher_note` and `shared_evidence_group` in a copy and returns it. |
| Direct chat / markdown table | Small batch (roughly ≤10 papers) | Researcher confirms decisions by ID in chat; lead writes them to `reconciliation_v2.csv`. |

## What every format shows per record

Open on records needing judgement first — **disagreements**, then **`UNSURE`**, then **agreed exclusions with mismatched reason codes**, then **agreed inclusions** and **agreed exclusions** (all reachable for confirmation or override).

Show for each record:

- stable ID, title, author/year, PDF filename and any open question carried forward;
- both reviewers' `decision`, `exclusion_reason`, `answer_to_question`, verified verbatim `evidence` quotations with PDF page numbers, `confidence` and any spot-check correction from the lead;
- editable fields: `researcher_decision` (`INCLUDE` / `EXCLUDE`), `researcher_reason` (mandatory when `EXCLUDE`), `researcher_note` (including any inclusion qualification), and `shared_evidence_group` (optional label linking multiple reports of one study or sample).

## Reading back and handling rules

1. **Every record needs an explicit decision.** A blank `researcher_decision` stays pending; never infer approval from silence.
2. **Every `EXCLUDE` needs one valid reason code.** If the researcher's explanation spans two exclusion codes, **ask which code to record** rather than picking one automatically from the hierarchy.
3. **Amendments over one-off patches.** If a researcher decision reveals an unstated rule or changes a criterion boundary, pause adjudication, draft a dated amendment in the criteria file stating its scope, and reassess affected records under the amended criteria.
4. **Shared evidence.** Flag multiple reports of the same empirical project, sample or dataset with a shared `shared_evidence_group` label (for example `STUDY-01`). PRISMA 2020 reports both *reports of included studies* and *studies included in review*.
5. **Confirm the complete final set.** Present the full included list (with qualifications and shared-evidence groups) and the full-text exclusion breakdown by reason for explicit confirmation before writing final PRISMA numbers or drafting methods prose.
