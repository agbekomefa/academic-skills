# Synthetic search-strategy example

An invented worked example on rainwater harvesting adoption in commercial buildings. None of the authors, journals, DOIs, exports or hit counts are real.

## What the set exercises

- **Concept framing and translation (`queries-valid.csv`):** three core `AND` blocks (water-harvesting system `AND` commercial building type `AND` adoption/decision factor) translated cleanly across Scopus, Web of Science, PubMed, ScienceDirect (split into two sub-queries of 8 and 7 Boolean connectors with zero wildcards), EBSCOhost, ProQuest and IEEE Xplore.
- **Deterministic syntax defect detection (`queries-flawed.csv`):** four deliberately broken queries catching Scopus bare `NOT` + `NEAR/3`, PubMed `[UNVERIFIED]` + lowercase `and` + `?` + 3-letter `car*`, ScienceDirect > 8 Booleans + `*`, and Web of Science unparenthesised mixed `AND`/`OR` + 2-letter `ab*`.
- **Seed-paper recall iteration (`seeds.csv`, `scopus-test-export_v1.csv`, `scopus-test-export_v2.ris`):** `v1` misses seed `S04` ("stormwater capture" in "commercial retail parks") — illustrating how `seed-check` diagnoses a missing synonym — and `v2` (RIS format) retrieves all 5 of 5 seeds after expanding Blocks 1 and 2.
- **PRISMA-S log audit (`search-log_v1.csv`, `search-log_v1.md`):** both CSV and Markdown table formats audited by `check_query.py log-check`, confirming every executed row has ISO dates, integer hit counts, valid syntax and a verified total of 343 identified records.

## Try the script

Run from the repository root:

```bash
python3 skills/search-strategy/scripts/check_query.py syntax \
  --batch examples/synthetic-search/queries-valid.csv

python3 skills/search-strategy/scripts/check_query.py syntax \
  --batch examples/synthetic-search/queries-flawed.csv

python3 skills/search-strategy/scripts/check_query.py seed-check \
  --seeds examples/synthetic-search/seeds.csv \
  --results examples/synthetic-search/scopus-test-export_v1.csv \
  --allow-misses

python3 skills/search-strategy/scripts/check_query.py seed-check \
  --seeds examples/synthetic-search/seeds.csv \
  --results examples/synthetic-search/scopus-test-export_v2.ris

python3 skills/search-strategy/scripts/check_query.py audit-export \
  --results examples/synthetic-search/scopus-test-export_v1.csv \
  --top 10

python3 skills/search-strategy/scripts/check_query.py log-check \
  --log examples/synthetic-search/search-log_v1.csv \
  --require-all-executed

python3 skills/search-strategy/scripts/check_query.py log-check \
  --log examples/synthetic-search/search-log_v1.md \
  --require-all-executed
```
