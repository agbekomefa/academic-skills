# Concept frameworks, block design and term-development methods

Match the concept framework to the review type and research question, select only the **2 to 4 core blocks** that must co-occur in titles, abstracts or keywords, and pick the term-development method that fits your starting materials and tools.

## Choosing a framework

| Framework | Elements | Best suited for | Notes on search blocks |
|---|---|---|---|
| **PICO / PICOS** | **P**opulation, **I**ntervention, **C**omparator, **O**utcome (, **S**tudy design) | Clinical, engineering or policy intervention effectiveness (systematic reviews) | Usually search **P AND I** (or **P AND I AND O**). Rarely make **C** a mandatory `AND` block (many eligible studies omit comparator wording from abstracts). Handle **S** via validated filters or screening unless results are unmanageable. |
| **PCC** | **P**opulation, **C**oncept, **C**ontext | **JBI scoping reviews** and evidence maps | All three facets often map cleanly to **2 or 3 `AND` blocks**. Keep Context broad if geographic or sector terms are often implicit in titles/abstracts. |
| **SPIDER** | **S**ample, **P**henomenon of **I**nterest, **D**esign, **E**valuation, **R**esearch type | Qualitative and mixed-methods reviews | Search **S AND PI** (optionally **E**). Adding **D** and **R** as `AND` blocks frequently misses qualitative papers whose abstracts do not name a methodology label. |
| **CIMO** | **C**ontext, **I**ntervention, **M**echanism, **O**utcome (Denyer & Tranfield, 2009) | Management, organisational, innovation and construction-management reviews | Typically search **C AND I** (or **C AND I AND O**). **Mechanism** is rarely named explicitly in titles and abstracts and is usually extracted during synthesis rather than required in the search string. |
| **PEO / PECO** | **P**opulation, **E**xposure, (**C**omparator), **O**utcome | Observational, risk-factor, adoption or barrier/enabler studies | Search **P AND E** (optionally **O** if the outcome is tightly defined and routinely named in abstracts). If Population labels vary widely (e.g. "employees", "workers", "users", "operators", or omitted), consider searching **Setting AND Exposure** and screening Population at title/abstract. |
| **SPICE** | **S**etting, **P**erspective, **I**ntervention/phenomenon, **C**omparison, **E**valuation | Service delivery, library/information science, built-environment and public-sector reviews | Typically **Setting/Perspective AND Intervention/phenomenon**. Avoid forcing Comparison and Evaluation into the string unless precision is the primary goal. |

## The 2–4 core `AND` blocks rule

Each additional `AND` block multiplies the chance that a relevant paper is missed because its abstract left one facet implicit.

- **2 blocks** (`A AND B`): highest sensitivity; ideal for emerging topics, scoping reviews, narrow theoretical models (e.g. TAM in manufacturing), or domains where population/outcome labels vary widely.
- **3 blocks** (`A AND B AND C`): standard balance for most systematic and scoping reviews (for example Setting `AND` Technology/Intervention `AND` Phenomenon/Outcome).
- **4 blocks** (`A AND B AND C AND D`): use only when a 3-block search returns an unscreenable volume of noise and every benchmark paper explicitly contains all four facets in its title, abstract or keywords.
- **5 or more blocks**: almost always over-constrained. Collapse overlapping facets into one `OR` block, or move secondary facets (study design, outcome sub-type, geography, user subgroup) to title-and-abstract screening criteria.

## Term-development methods (report which one you used in PRISMA-S)

| Method | When to use | How it works |
|---|---|---|
| **Assistant-led web pearl growing** | Researcher starts from a question with no seeds yet, and the chat/agent has web search | Assistant finds 6–10 real, verified candidate papers (plus 1–2 published reviews) online, presents them in an interactive artefact with full abstracts for 1-minute confirmation, and harvests real title/abstract/author keywords — avoiding an extra exploratory database export and keeping benchmark seeds independent of the draft string. |
| **Researcher-supplied pearl growing (JBI 3-step)** | Researcher already holds 3–10 benchmark papers (citations, PDFs, RIS or CSV) | Extract exact title phrases, abstract wording, author keywords and database index terms from the supplied seeds, then expand synonyms, UK/US variants, hyphenation, truncation and proximity. |
| **Prior-review adaptation** | One or more published systematic/scoping reviews already cover an adjacent scope | Inspect published search strings, retain proven high-yield terms, update for newer terminology (e.g. `Industry 5.0`), and PRESS-audit the adapted strings. |
| **Objective / text-mining frequency analysis (Hausner et al., 2012)** | Researcher uploads a single pilot CSV/RIS export (or a development set of relevant records) | Run `scripts/check_query.py audit-export` to count top author keywords and title/abstract phrases, check whether filters were applied, and measure false-positive noise around suspect acronyms (e.g. bare `TAM`). |
| **Structured conceptual expansion** | Fast offline build with no seeds and no web search | Build a transparent concept table directly from the framework and domain terminology, clearly marking each term's source and screening for bare polysemous acronyms before execution. |

## Filters vs conceptual blocks

Prefer database filters (applied after running the search string, and documented with pre-filter and post-filter hit counts in PRISMA-S) for:
- **Publication years** (when justified by a clear milestone, prior review date or policy change).
- **Document types** (for example excluding editorials, errata or book reviews; keep conference papers in engineering, computing and construction management where key empirical work appears in proceedings).
- **Language** (report explicitly as a limitation if restricted to English only).

Verify whether a database filter excludes unindexed recent articles ("in press" / ahead-of-print records often lack language or publication-type tags in MEDLINE/PubMed).

## References

- Denyer, D., & Tranfield, D. (2009). Producing a systematic review. In D. A. Buchanan & A. Bryman (Eds.), *The SAGE Handbook of Organizational Research Methods* (pp. 671–689). SAGE.
- Hausner, E., Waffenschmidt, S., Kaiser, T., & Simon, M. (2012). Routine development of objectively derived search strategies. *Systematic Reviews*, 1, 19. https://doi.org/10.1186/2046-4053-1-19
- Peters, M. D. J., Godfrey, C., McInerney, P., Munn, Z., Tricco, A. C., & Khalil, H. (2020). Scoping reviews. In *JBI Manual for Evidence Synthesis*. JBI.
