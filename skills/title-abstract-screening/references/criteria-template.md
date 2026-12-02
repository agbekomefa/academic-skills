# Screening criteria (template)

Copy into `[review]-screening-criteria_v1.md` and fill in with the researcher. The blind copy given to reviewers omits the Screening procedure and Researcher rulings sections.

---

# [Review]: title-and-abstract screening criteria

**Approval.** The researcher agreed each criterion below on [date]. The criteria govern the [n] records listed in [records and deduplication v1](…), identified by [ID scheme: reference manager record ID or assigned screening ID]. A change after screening has begun needs a dated amendment and a note of which records to re-screen.

## Research target

[One sentence: the population or setting, the phenomenon and the evidence type, and what must be the outcome.]

## Criteria

1. **[Setting/population].** [What qualifies, what is excluded, and the rule for mixed samples.]
2. **[Phenomenon/technology].** [What must be explicit; the rule for broader studies, which qualify only where the relevant findings are separable.]
3. **[Outcome].** [What must be the explained or described outcome. State that studies using it only as a predictor of something else are excluded.]
4. **[Evidence].** [Which primary evidence counts; how reviews and conceptual papers are treated.]
5. **Publication type.** [Allowed and excluded types, including proceedings volumes, editorials, chapters, and conference papers published as book chapters.]
6. **Date.** [Window; whether online-first counts; records dated after the window.]
7. **Language.** [Language; an English abstract alone does not satisfy this when the full text is in another language.]
8. [Any lens or framework that is explicitly *not* a selection criterion.]

## Decision codes

| Code | Apply when |
|---|---|
| `ADV` | Advance to full text: every criterion positively indicated. |
| `UNC` | Uncertain: the record positively signals the target but leaves a decisive question open. State the signal and the exact question. |
| `REV` | Relevant literature review (only if context lists are kept). |
| `CON` | Relevant conceptual or policy analysis (only if context lists are kept). |
| `EX` | Exclude, with the first clear reason in this order: [`DOC`, `LANG`, `SETTING`, …, `OUTCOME`, `EVIDENCE`]. |

Each decision is logged with a short reason.

## Screening procedure

Two AI screeners work independently and blind to each other's decisions: [reviewer 1 model] and [reviewer 2 model]. Each applies these criteria to all [n] records and logs one code per record with a short reason. The researcher decides:

- every record on which the two disagree about advancing (any split involving `ADV` or `UNC`);
- every record either screener codes `UNC`, and every record both code `ADV`;
- every other disagreement between the two codes;
- [if context lists are kept: records both code `REV` or both code `CON`;]
- a pre-agreed random sample of records both exclude (default 10%, rounded up, at least 10, or all if fewer), drawn with a recorded seed; an overturned exclusion pauses adjudication while the cause and affected records are checked.

If the researcher repeatedly overrules both screeners, adjudication pauses and the distinction becomes a dated amendment. Agreement between the screeners is reported. The researcher's decisions are final, and the paper discloses the use of AI screeners.

## Researcher rulings

[Record ID, decision, rule it illustrates, date; or "calibration example" if it was a test of a provisional rule. Removed from the blind copy reviewers receive.]

## Clarifications and amendments

[Dated entries: what changed, who decided, what prompted it, its scope, and which records are re-screened.]
