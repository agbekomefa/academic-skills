# Full-text eligibility criteria (template)

Use when running `full-text-screening` standalone (or when the researcher agrees separate full-text criteria). Copy into `[review]-fulltext-criteria_v1.md` and freeze with the researcher before launching reviewers. The **blind criteria copy** given to reviewers omits the Procedure and Researcher rulings sections.

---

# [Review]: full-text eligibility criteria

**Approval.** The researcher agreed and froze each criterion below on [date]. These criteria govern the [n] full-text records listed in `[review]-pdf-map_v1.csv`. Any change after full-text assessment begins requires a dated amendment stating its scope and which records are reassessed.

## Research target

[One or two sentences: the population or setting, phenomenon or intervention, required empirical evidence and outcome.]

## Criteria

1. **[Setting / population].** [What qualifies, what is excluded, and how mixed samples are handled — for example whether target-group findings must be reported separately.]
2. **[Phenomenon / intervention / exposure].** [What must be examined directly rather than mentioned in passing.]
3. **[Outcome].** [What must be measured, explained or described.]
4. **[Evidence and study design].** [Which primary designs qualify; how literature reviews, conceptual papers, protocols and conference abstracts are coded.]
5. **Publication type.** [Included and excluded document types — for example peer-reviewed articles, theses, industry reports, editorials, errata.]
6. **Date.** [Publication window; whether online-first or preprints qualify.]
7. **Language.** [Eligible full-text languages.]
8. **Non-criteria (optional).** [Any theory, method or quality threshold that is explicitly *not* a basis for exclusion at full text.]

## Decision codes and exclusion-reason hierarchy

PRISMA 2020 requires a reason for every report excluded at full text. Apply exclusion codes in the stated order below and record the **first** code that clearly applies.

| Code | Apply when |
|---|---|
| `INCLUDE` | Full text satisfies every criterion. |
| `UNSURE` | Full text genuinely cannot settle a decisive criterion; state what is missing or ambiguous. |
| `EXCLUDE` | Full text fails at least one criterion; give the first applicable reason code below. |

**Ordered exclusion reason codes** (adapt to the review):

1. `DOC` — Ineligible publication or document type (for example editorial, abstract only, secondary review where excluded).
2. `LANG` — Full text not in an eligible language.
3. `DATE` — Published outside the eligible date window.
4. `SETTING` — Ineligible population, sector or setting (or mixed sample without separable findings).
5. `SCOPE` — Phenomenon or intervention not directly examined.
6. `OUTCOME` — Required outcome not reported.
7. `EVIDENCE` — Lacks required empirical data or eligible study design.
8. `DUP` — Duplicate report of another retrieved full text (note: multiple papers from the same study/sample that report distinct findings are normally included and linked via `shared_evidence_group` rather than dropped as exact duplicates; state the rule explicitly).

## Assessment procedure

*(Remove this section from the blind criteria copy given to reviewers.)*

Two independent blind AI reviewers ([reviewer 1 model] and [reviewer 2 model]) assess every retrieved full text against the criteria above and support every decision with verbatim quotations verified on their cited PDF page. The lead agent checks outputs by script, reconciles disagreements and spot-checks factual claims. The researcher decides all disagreements and `UNSURE` records, confirms or overrides agreed recommendations, approves any dated amendment and confirms the final included list.

## Researcher rulings and calibration notes

*(Remove this section from the blind criteria copy given to reviewers.)*

[Record ID, decision, reason and date for any prior or calibration rulings.]

## Clarifications and amendments

[Dated entries: date, what changed, who approved it, what prompted it, its scope and which records were reassessed.]
