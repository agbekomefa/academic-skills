# PRESS 2015 pre-execution checklist

Adapted from the **Peer Review of Electronic Search Strategies (PRESS) 2015 Guideline Statement** (McGowan et al., 2016). Run this 6-domain check on every translated search string after `scripts/check_query.py syntax` passes and before final execution.

| Domain | What to check | Common defects to flag |
|---|---|---|
| **1. Translation of the research question** | Does the search match the review question, framework (PICO/PCC/SPIDER/CIMO/PEO) and scope? Are the right 2–4 core concepts searched? | Over-constraining with 5+ `AND` blocks (collapses recall); omitting a core concept; searching an outcome or study-design facet that abstracts rarely state; missing a key population or setting synonym. |
| **2. Boolean and proximity operators** | Are `AND`, `OR`, `NOT` (and Scopus `AND NOT`) used correctly? Are all `OR` blocks parenthesised? Are proximity distances appropriate and using the target database's syntax? | Mixed unparenthesised `AND`/`OR`; overly narrow proximity (`W/1` or `NEAR/1` where `W/3` or `NEAR/3` is needed); dangerous conceptual `NOT` dropping valid comparative papers; cross-database operator leaks (`W/n` in WoS, `NEAR/n` in Scopus, `N3` in PubMed). |
| **3. Subject headings (database-specific)** | Are controlled-vocabulary headings relevant, correctly exploded/unexploded, paired with free-text keywords (never relied on alone), and **verified** against the live thesaurus? | Fabricated or outdated MeSH/Emtree/CINAHL terms; missing `[UNVERIFIED]` check; relying solely on subject headings (misses unindexed/recent papers); searching MeSH tags in Scopus or WoS. |
| **4. Text-word searching (free text)** | Are titles, abstracts and author keywords searched adequately? Are synonyms, UK/US spelling variants, acronyms, full forms and truncation balanced? | Missing UK/US variants (`organisation`/`organization`); over-truncating short stems (`man*`, `com*`, `car*`); under-truncating singular/plural forms; unexpanded or polysemous acronyms (`AI`, `BIM`, `CLT`, `EV`) flooding results without context; searching full text unintentionally when title/abstract was meant. |
| **5. Spelling, syntax and line numbers** | Are all terms spelt accurately? Are parentheses, quotes, field tags and database limits valid? | Typos in keywords; curly quotes (`“”`); mismatched parentheses; PubMed lowercase `and`/`or`; WoS `< 3`-char truncation; ScienceDirect > 8 Boolean operators or wildcards; broken line-number combinations in multi-line Ovid/EBSCO searches. |
| **6. Limits and filters** | Are date, language, publication-type and geographic filters justified by the protocol and appropriate for each database? | Unjustified date cut-offs; language limits not documented; PubMed publication-type/language filters accidentally dropping brand-new "in-process" / ahead-of-print records; unvalidated methodological filters presented as validated. |

## Assessment rating (per domain)

When recording a PRESS review (either the lead's self-audit or an independent blind PRESS reviewer), rate each of the six domains:
- **No revisions** — sound as drafted.
- **Revision suggested** — minor improvement to sensitivity, precision or clarity.
- **Revision required** — substantive logic, syntax, thesaurus or scope defect that must be fixed before execution.

## Reference

- McGowan, J., Sampson, M., Salzwedel, D. M., Cogo, E., Foerster, V., & Lefebvre, C. (2016). PRESS Peer Review of Electronic Search Strategies: 2015 Guideline Statement. *Journal of Clinical Epidemiology*, 75, 40–46. https://doi.org/10.1016/j.jclinepi.2016.01.021
