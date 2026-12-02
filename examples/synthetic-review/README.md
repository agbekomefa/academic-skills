# Synthetic example

Twenty invented records for an invented review question: *what shapes the adoption of solar water heating by small hotels and guesthouses?* Every title, abstract and author is made up. Record S020 contains an instruction addressed to the reviewer, to test that reviewers treat records as data.

| File | What it is |
|---|---|
| `records.csv` | The records as a researcher would attach them |
| `records.jsonl` | The same records as the skill's records file |
| `reviewer1.csv`, `reviewer2.csv` | Two illustrative reviewer outputs (written for the example, not produced by a model) |
| `locked-rulings.csv` | Two calibration rulings |
| `reconciliation_v1.csv`, `reconcile-output.txt` | What `screen.py reconcile` produces from them |
| `dedupe-candidates.csv` | What `dedupe.py` produces (no duplicates) |

To try the whole workflow, attach `records.csv` in a chat or agent with the skill installed and say "screen these records".
