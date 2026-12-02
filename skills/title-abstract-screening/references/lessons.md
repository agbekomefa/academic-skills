# Lessons behind the safeguards

Each safeguard in `SKILL.md` answers something that went wrong, or nearly did, in an earlier AI-assisted review. Read this once so the rules are applied for their reasons.

| What happened | Safeguard |
|---|---|
| The lead session acted as reviewer 1. It read only the first 65–85 words of most abstracts (median 215), and nobody noticed until after adjudication. It had also drafted the criteria with the researcher, so its screen was not independent. | The lead never screens. Reviewers are fresh agents that know only the written criteria and records. Outputs carry `abstract_end`, checked by script. |
| Clarifications arrived about 200 records into one reviewer's pass, and whether earlier records were rechecked was not recorded. | Criteria are frozen before screening; a mid-pass clarification stops the screen and restarts it on the amended file. |
| A rerun with full abstracts raised κ from 0.78 to 0.87 and routed four new records to the researcher. | After a rerun, keep decisions already made and route only records whose tier changes. |
| Proposed search strings could easily have been reported as executed. | Record the search as executed; list unconfirmed parts as gaps. |
| The criteria allowed the phenomenon as a predictor until the researcher said it had to be the outcome. | Settle outcome versus predictor before screening. |
| The researcher approved draft criteria in the abstract, then changed them after seeing the screen. | The researcher judges real titles and abstracts before the criteria are frozen. |
| A calibration question gave only "case 3"; the researcher could not tell which paper was meant. | Every question names the paper and keeps its full title and abstract visible. |
| Three agents screened non-overlapping ranges, each checked by one QA agent. | Two reviewers each assess every record. |
| Manual triage lived in loose text files outside the ledger. | Decisions are made on one adjudication surface and read back into one reconciliation file. |
| The researcher excluded 17 of 36 records both reviewers advanced, while all seven sampled exclusions were confirmed. The problem was a missing rule (technical tests versus actual project decisions), found only at the end. | Run the override check early in adjudication and turn a pattern into a dated amendment. |
| One reviewer received project and memory context automatically, despite a fresh session. | Check what context each reviewer received; record exposure and rerun if it saw a ruling. |
