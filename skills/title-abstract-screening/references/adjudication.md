# Researcher adjudication

The researcher decides every routed record. The aim is that they spend their time on decisions, not on moving files, and that every decision comes back intact.

## Choosing the format

Offer what works here, best first. For a connected page or a file route, first save one test decision by ID and read it back; chat needs no test.

| Format | When | How decisions return |
|---|---|---|
| Connected interactive page | The platform hosts a page the lead can read (for example a hosted interactive page with its own storage) | Lead reads the saved decisions directly. Export as backup. |
| Uploaded file | Attachment-based review in chat | Researcher uploads the completed workbook or decision file in the same chat. |
| Excel workbook | Researcher prefers a spreadsheet | Upload or authorised file. Text IDs, filters, decision dropdowns. |
| Standalone HTML | No connected page | Autosave to a chosen file where the browser supports it; otherwise export. Disclose the manual step before the researcher chooses. |
| Chat | Few records, or the researcher wants everything in the conversation | Lead records explicit choices by ID after each batch. |

Reading a file from a device folder (such as Downloads) needs explicit permission for that location. Reuse the chosen format through final confirmation.

## What every format shows

- Opens on the records needing a decision: disagreements and uncertain records first, then records both reviewers advanced, then the check sample.
- Every other record is reachable: locked rulings (marked, reopenable on request), context records and auto exclusions.
- Per record: stable ID, title, source, type, complete abstract, both reviewers' codes and reasons, and editable decision (Advance / Uncertain / Exclude), reason and note.
- A count of decisions remaining. Quick to decide and move on; easy to revisit.
- One-record-at-a-time view and a list view of the complete advance set.

HTML and connected pages must save, reload and resume. Before delivery, check (by script, or by hand where no code runs) that every ID, title, abstract and reviewer note in the page matches the reconciliation file, that locked rulings are preserved, and that selecting, revising, clearing, saving and reloading work.

## The pause on a pattern

After the first ten or so decisions on records both reviewers coded `ADV`, read the decisions back, write them into an interim copy of the reconciliation file, and run `scripts/screen.py overrides` on it. On a connected page, ask the researcher to say when they reach that point, or show a prompt on the page. Run it again at the end.

It pauses when the researcher overturns any sampled exclusion, or repeatedly excludes records both reviewers coded `ADV` (default: three, or 20% of at least five). Exclusions of records a reviewer marked `UNC` are reported but do not trigger the pause, because the reviewers already flagged doubt there. Then:

1. State the distinction in plain words ("you are excluding technical tests that report no project decision"). Ask the researcher to confirm or correct it; ask for reasons if none were given.
2. Find the other records it affects, in both directions, including auto exclusions.
3. Propose a dated amendment with its scope. Once approved, rescreen the affected records under it rather than patching them one by one, route the results to the researcher, and record the effect.

A single override needs no pause. A pattern means the criteria are missing a rule, and the methods log should show when the rule was added.

## Reading back

Read back every decision. `UNC` is a decision (full text, with its question); a blank is unanswered and stays pending; never infer approval from silence. Write the decisions into reconciliation v2 and check that only the researcher columns changed. A reason is not required for title-and-abstract exclusions under PRISMA 2020, but reasons make the pause useful, so invite a few words where a decision overturns both reviewers. If the researcher's reasons span more than one exclusion code, ask which one to record; do not pick it for them, even by the order of exclusion reasons.
