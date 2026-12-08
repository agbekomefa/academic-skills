# Database syntax and translation rules

Translate from a single canonical concept table into each target database systematically (Bramer et al., 2018). Never copy-paste one database's field tags or proximity operators into another without translating them.

## Quick reference by database

| Database (`--db` key) | Typical title/abstract/keyword field | Boolean operators | Proximity operators | Wildcards | Key pitfalls & hard limits |
|---|---|---|---|---|---|
| **Scopus** (`scopus`) | `TITLE-ABS-KEY(...)` (or `TITLE(...)`, `ABS(...)`, `AUTHKEY(...)`, `KEY(...)`) | `AND`, `OR`, `AND NOT` | `W/n` (any order), `PRE/n` (ordered) | `*` (0+ chars), `?` (1 char) | Uses **`AND NOT`**, not bare `NOT`. `"..."` is loose phrase (ignores punctuation/plurals); `{...}` is exact phrase. `OR` binds tighter than `AND` — always parenthesise `OR` blocks. |
| **Web of Science** (`wos`) | `TS=(...)` (title, abstract, author keywords, Keywords Plus); `TI=(...)`, `AB=(...)`, `AK=(...)` | `AND`, `OR`, `NOT` | `NEAR/n` (any order) | `*` (0+ chars), `?` (1 char), `$` (0 or 1 char) | Right truncation requires **at least 3 characters** before `*` (`abc*`). Field tags require `=`. Do not use `W/n` or `PRE/n`. |
| **PubMed / MEDLINE** (`pubmed`) | `[tiab]` / `[Title/Abstract]`, `[ti]`, `[tw]`, `[MeSH Terms]` / `[mh]` / `[mh:noexp]` | **Uppercase only**: `AND`, `OR`, `NOT` | `"word1 word2"[tiab:~n]` (field-specific proximity) | `*` (right truncation only; min 4 chars before `*`) | Lowercase `and`/`or`/`not` are treated as text, not operators. **`?` and `$` are not supported.** Truncation disables Automatic Term Mapping (ATM). Verify every `[MeSH Terms]` heading in the live MeSH Browser — tag unverified candidates `[UNVERIFIED]`. |
| **ScienceDirect** (`sciencedirect`) | Title, abstract or author-specified keywords box (Advanced Search) | `AND`, `OR`, `NOT` (uppercase) | **None supported** | **None supported** (no `*`, no `?`) | **Hard limit of 8 Boolean connectors per field.** Automatic lemmatisation handles basic plurals/variants. Split complex strategies into logged sub-queries and deduplicate exports together. |
| **EBSCOhost** (`ebsco`) | `TI`, `AB`, `SU` (Subject), `KW` (Author Keywords), `DE` / `MH` (exact thesaurus headings) | `AND`, `OR`, `NOT` | `Nn` (any order, e.g. `N3`), `Wn` (ordered, e.g. `W2`) | `*` (0+ chars), `?` (1 char), `#` (0 or 1 char) | No slash in proximity (`N3`, not `NEAR/3` or `W/3`). Exact thesaurus field varies by database (`MH` in CINAHL/MEDLINE, `DE` in Business Source/ERIC/PsycInfo). |
| **ProQuest** (`proquest`) | `noft(...)` (anywhere except full text: title, abstract, subjects); `ti(...)`, `ab(...)`, `su(...)` | `AND`, `OR`, `NOT` | `NEAR/n` (or `N/n`), `PRE/n` (or `P/n`) | `*` (0+ chars), `?` (1 char) | `noft(...)` is the standard equivalent of Scopus `TITLE-ABS-KEY` / WoS `TS=`. Do not use Scopus `W/n`. |
| **IEEE Xplore** (`ieee`) | Command Search: `"Document Title":`, `"Abstract":`, `"Author Keywords":`, `"Index Terms":`, `"All Metadata":` | `AND`, `OR`, `NOT` | `NEAR/n` (any order), `ONEAR/n` (ordered) | `*` (0+ chars, min 3 chars), `?` (1 char) | Command Search caps wildcards per query (keep to <= 8 wildcards; split if needed). Quote field names with a trailing colon. |

## Universal rules across all databases

1. **Parenthesise every `OR` block.** Even where a database documents operator precedence (`AND` before `OR` in WoS/PubMed vs `OR` before `AND` in Scopus), explicit parentheses prevent silent logic inversions during translation.
2. **Straight ASCII quotes only.** Replace typographic curly quotes (`“ ” ‘ ’`) and non-breaking spaces with straight quotes (`"`) and normal spaces before pasting into any database search box.
3. **UK/US spelling and hyphenation.** Unless a database explicitly normalises spelling (PubMed ATM does for unquoted single terms; ScienceDirect partially lemmatises), include both variants (`organi?ation*` where `?` is supported, or `"organisation*" OR "organization*"` in PubMed and ScienceDirect). Hyphens are usually treated as spaces, so `"mass timber"` matches `mass-timber`, but test compound terms (`"cross-laminated"` vs `"cross laminated"` vs `crosslaminated`).
4. **Controlled vocabulary anti-hallucination rule.**
   - PubMed uses **MeSH**, Embase uses **Emtree**, CINAHL uses **CINAHL Subject Headings**, ERIC uses **ERIC Descriptors**, PsycInfo uses **APA Thesaurus**. Scopus and Web of Science do not use a single hierarchical medical thesaurus (though Scopus indexes Emtree/Compendex/MeSH terms inside `INDEXTERMS` and `KEY`).
   - **Never present a recalled controlled-vocabulary heading as verified.** If a heading did not come directly from a seed paper's database record or a live thesaurus lookup by the researcher, tag it inline as `[UNVERIFIED — check database thesaurus]` (for example `"Housing"[MeSH Terms] [UNVERIFIED]`) and list it for researcher verification before execution.
   - `scripts/check_query.py` deliberately rejects any string containing `[UNVERIFIED` as not ready to execute.
5. **Handling ScienceDirect's 8-Boolean limit.**
   - Count every `AND`, `OR` and `NOT` in the search box. Keep the total **<= 8**.
   - Strategy A (single focused query): select the 2–3 highest-yield terms per block (relying on ScienceDirect's automatic plural/variant lemmatisation rather than wildcards) so total connectors <= 8.
   - Strategy B (split sub-queries): partition **one** concept block across two or more sub-queries while keeping the remaining blocks identical (never partition multiple blocks simultaneously, or cross-block combinations are silently dropped). Keep every sub-query <= 8 Boolean connectors, run all sub-queries on the same date, export all results, record each sub-query (`ScienceDirect (sub-query 1)`, `ScienceDirect (sub-query 2)`) in the PRISMA-S log, and remove duplicates before screening.

## Reference

- Bramer, W. M., de Jonge, G. B., Rethlefsen, M. L., Mast, F., & Kleijnen, J. (2018). A systematic approach to searching: an efficient and complete method to develop literature searches. *Journal of the Medical Library Association*, 106(4), 531–541. https://doi.org/10.5195/jmla.2018.283
