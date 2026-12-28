# Data files

| File | Contents |
|---|---|
| `sources.json` | 1,265 metadata records (1,191 OpenAlex, 47 Abaqus 2024 documentation entries, 27 GitHub repositories) plus query audit log |
| `concepts.json` | 168 bilingual concepts in 11 families |
| `rules.json` | 70 rules with severity, check hook, and sources |
| `archetypes.json` | 11 bridge playbooks with bilingual idealization/checks/limitations |
| `graph.json` | 1,514 nodes and 7,599 edges with deterministic 3D positions |
| `knowledge_stats.json` | Counts and distributions |
| `evidence/` | 120 cited excerpts and manifest |

`web/data/` contains copies of `sources.json`, `concepts.json`, `rules.json`, `archetypes.json`, and `graph.json` for the static site. Keep them in sync with `data/` after a rebuild (the CI workflow checks this).
