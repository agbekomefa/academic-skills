# Commercial rainwater harvesting adoption: PRISMA-S search log (synthetic example)

**Next action:** Hand over executed exports (343 total records identified across Scopus, Web of Science and two ScienceDirect sub-queries) to `title-abstract-screening` Stage 1 for deduplication.

Local conventions file read: none.
Verification mode: `scripts/check_query.py` (`syntax`, `seed-check`, `log-check`).

## 1. Review question and concept framework

- **Review type:** Scoping review (illustrative synthetic example)
- **Review question:** What factors influence the adoption of rainwater harvesting systems in commercial buildings?
- **Framework:** PCC (Population/Context: commercial buildings; Concept: rainwater harvesting systems and adoption/decision factors)
- **Core `AND` blocks (3):** Water-harvesting system `AND` Commercial building type `AND` Adoption / decision factor
- **Target posture:** High sensitivity

## 2. Database search summary (PRISMA-S items 1–13)

| database | interface_platform | status | search_date | exact_query | limits_filters | records_retrieved | seeds_retrieved |
|---|---|---|---|---|---|---|---|
| scopus | Scopus (Elsevier) | executed | 2026-12-08 | `TITLE-ABS-KEY(("rainwater harvesting" OR "rain water harvesting" OR "roof-water collection" OR "rainwater reuse" OR "stormwater capture" OR "water harvesting") AND ("commercial building*" OR "office building*" OR "shopping cent*" OR "retail park*" OR "hotel*" OR "business premise*") AND (adopt* OR uptake OR barrier* OR driver* OR perception* OR "decision-making" OR "decision making" OR "financial viability"))` | Years 2015-2026; English; Article, Conference Paper | 142 | 5/5 |
| wos | Web of Science Core Collection (Clarivate) | executed | 2026-12-08 | `TS=(("rainwater harvesting" OR "rain water harvesting" OR "roof-water collection" OR "rainwater reuse" OR "stormwater capture" OR "water harvesting") AND ("commercial building*" OR "office building*" OR "shopping cent*" OR "retail park*" OR hotel* OR "business premise*") AND (adopt* OR uptake OR barrier* OR driver* OR perception* OR "decision-making" OR "decision making" OR "financial viability"))` | Years 2015-2026; English; Articles, Proceedings Papers | 118 | 5/5 |
| sciencedirect (sub-query 1) | ScienceDirect (Elsevier) | executed | 2026-12-08 | `("rainwater harvesting" OR "rainwater reuse" OR "water harvesting") AND ("commercial building" OR "office building" OR hotel) AND (adoption OR barrier OR driver)` | Years 2015-2026; Research articles; Title, abstract or author-specified keywords | 54 | 4/5 |
| sciencedirect (sub-query 2) | ScienceDirect (Elsevier) | executed | 2026-12-08 | `("stormwater capture" OR "roof-water collection") AND ("commercial building" OR "office building" OR hotel) AND (adoption OR barrier OR driver)` | Years 2015-2026; Research articles; Title, abstract or author-specified keywords | 29 | 2/5 (combined 5/5) |

- **Total records identified across executed databases:** 343

## 3. Iteration log

- **v1 → v2 (2026-12-08):** Initial Scopus test export (`scopus-test-export_v1.csv`) retrieved 4 of 5 seeds, missing `S04` ("Municipal bylaw compliance and stormwater capture adoption in commercial retail parks across Gaborone"). Added `"stormwater capture"` to Block 1 and `"retail park*"` to Block 2; `scopus-test-export_v2.ris` retrieved 5 of 5 seeds.
