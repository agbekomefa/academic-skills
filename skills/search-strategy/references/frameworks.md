# Concept frameworks and block design

Match the concept framework to the review type and research question, then select only the **2 to 4 core blocks** that must co-occur in an article's title, abstract or indexing fields.

## Choosing a framework

| Framework | Elements | Best suited for | Notes on search blocks |
|---|---|---|---|
| **PICO / PICOS** | **P**opulation, **I**ntervention, **C**omparator, **O**utcome (, **S**tudy design) | Clinical, engineering or policy intervention effectiveness (systematic reviews) | Usually search **P AND I** (or **P AND I AND O**). Rarely make **C** a mandatory `AND` block (many eligible studies omit comparator wording from abstracts). Handle **S** via validated filters or screening unless results are unmanageable. |
| **PCC** | **P**opulation, **C**oncept, **C**ontext | **JBI scoping reviews** and evidence maps | All three facets often map cleanly to **2 or 3 `AND` blocks**. Keep Context broad if geographic or sector terms are often implicit in titles/abstracts. |
| **SPIDER** | **S**ample, **P**henomenon of **I**nterest, **D**esign, **E**valuation, **R**esearch type | Qualitative and mixed-methods reviews | Search **S AND PI** (optionally **E**). Adding **D** and **R** as `AND` blocks frequently misses qualitative papers whose abstracts do not name a methodology label. |
| **CIMO** | **C**ontext, **I**ntervention, **M**echanism, **O**utcome (Denyer & Tranfield, 2009) | Management, organisational, innovation and construction-management reviews | Typically search **C AND I** (or **C AND I AND O**). **Mechanism** is rarely named explicitly in titles and abstracts and is usually extracted during synthesis rather than required in the search string. |
| **PEO / PECO** | **P**opulation, **E**xposure, (**C**omparator), **O**utcome | Observational, risk-factor, adoption or barrier/enabler studies | Search **P AND E** (optionally **O** if the outcome is tightly defined and routinely named in abstracts). |
| **SPICE** | **S**etting, **P**erspective, **I**ntervention/phenomenon, **C**omparison, **E**valuation | Service delivery, library/information science, built-environment and public-sector reviews | Typically **Setting/Perspective AND Intervention/phenomenon**. Avoid forcing Comparison and Evaluation into the string unless precision is the primary goal. |

## The 2–4 core `AND` blocks rule

Each additional `AND` block multiplies the chance that a relevant paper is missed because its abstract left one facet implicit.

- **2 blocks** (`A AND B`): highest sensitivity; ideal for emerging topics, scoping reviews, or narrow technical domains.
- **3 blocks** (`A AND B AND C`): standard balance for most systematic and scoping reviews (for example Population/Setting `AND` Technology/Intervention `AND` Phenomenon/Outcome).
- **4 blocks** (`A AND B AND C AND D`): use only when a 3-block search returns an unscreenable volume of noise and every seed paper explicitly contains all four facets in its title, abstract or keywords.
- **5 or more blocks**: almost always over-constrained. Collapse overlapping facets into one `OR` block, or move secondary facets (study design, outcome sub-type, geography) to title-and-abstract screening criteria.

## Filters vs conceptual blocks

Prefer database filters (with documented rationale in PRISMA-S) for:
- **Publication years** (when justified by a clear milestone, prior review date or policy change).
- **Document types** (for example excluding editorials, errata or book reviews; be cautious when excluding conference papers in engineering, computing or construction management, where key empirical work appears in proceedings).
- **Language** (report explicitly as a limitation if restricted to English only).

Verify whether a database filter excludes unindexed recent articles ("in press" / ahead-of-print records often lack language or publication-type tags in MEDLINE/PubMed).

## Reference

- Denyer, D., & Tranfield, D. (2009). Producing a systematic review. In D. A. Buchanan & A. Bryman (Eds.), *The SAGE Handbook of Organizational Research Methods* (pp. 671–689). SAGE.
- Peters, M. D. J., Godfrey, C., McInerney, P., Munn, Z., Tricco, A. C., & Khalil, H. (2020). Scoping reviews. In *JBI Manual for Evidence Synthesis*. JBI.
