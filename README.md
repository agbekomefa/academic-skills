# Academic Skills

Instructions and tools that AI assistants can follow to carry out specific research tasks (agent skills). Each skill works on its own and can also pass outputs forward where a review spans several stages.

| Skill | Runtime | What it does | Get started |
|---|---|---|---|
| Search strategy | Chat or agent | Structures concept blocks (PICO/PCC/SPIDER/CIMO/PEO), extracts seed-paper terms with strict `[UNVERIFIED]` thesaurus tagging, translates across seven databases (including ScienceDirect's 8-Boolean limit), runs Python syntax, seed-recall and PRESS 2015 checks, and produces a PRISMA-S search log. | [Guide](docs/search-strategy.md) · [Install](docs/search-strategy.md#install) · [Try the example](docs/search-strategy.md#quick-start) |
| Title-and-abstract screening | Chat or agent | Two independent blind AI reviewers screen literature search results. The researcher reviews advances, disagreements and sampled exclusions, then confirms the list for full-text retrieval. | [Guide](docs/title-abstract-screening.md) · [Install](docs/title-abstract-screening.md#install) · [Try the example](docs/title-abstract-screening.md#quick-start) |
| Full-text screening | Agent-only | Verifies retrieved PDFs, extracts page-marked text, runs two independent blind AI reviewers whose supporting quotations are checked on their cited PDF page, reconciles decisions with κ and verifies PRISMA 2020 full-text counts. | [Guide](docs/full-text-screening.md) · [Install](docs/full-text-screening.md#install) · [Try the example](docs/full-text-screening.md#quick-start) |

Each skill ships with standard-library Python verification scripts, automated tests and a worked synthetic example. [Testing log and limits](docs/testing-log.md)

## Licence

Apache-2.0. See [LICENSE](LICENSE).
