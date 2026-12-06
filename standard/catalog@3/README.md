# Decision catalog, version 3

The closed list of questions a study answers (PLAN.md section 5, appendix
B). Version 3, `catalog@3` (ADR-024): built by std-2c, frozen on the
owner's answer of 2026-12-05 as std-2c1 merged it, and tagged;
`standard/versions.yaml` holds its status and tree. Version 2 is `standard/catalog@2/`
(frozen 2026-11-21, ADR-020), version 1 `standard/catalog@1/` (frozen at
owner node N1 on 2026-11-17, ADR-004). What changed from version 2 is in
`migration.yaml`, each line with its record of `standard/BACKLOG.yaml`.

| File | Holds |
| --- | --- |
| `catalog.yaml` | name and version, the schema of the entries, the units, the design features, the entries in the order of the standard form, and what was left out of appendix B with the reason |
| `entries/<id>.yaml` | one entry: question, alternatives with statement templates, fixed rules, sources, probes (schema: `standard/schemas/catalog-entry.v1.schema.json`). No defaults: a house holds them (`standard/houses/<house>@<n>/defaults.yaml`) |
| `templates/<id>.yaml` | the compile template: one fragment per alternative, a yamaa fragment by ADaM dataset or parameters for the ARS and layout templates |
| `phrasings/<id>.yaml` | three natural variants of every statement (`plain`, `formal`, `brief`), each with the slots of its statement |
| `knowledge/<id>.md` | reading notes: where documents state the decision, words to look for, traps |
| `sources.yaml` | the public sources that entries cite |
| `probes.yaml` | probe recipes: the planted record that separates two alternatives |
| `migration.yaml` | what the step from `catalog@2` keeps: every alternative added, removed, renamed or changed in meaning |

Commands (see CLAUDE.md for the environment):

```text
specfirst catalog --catalog catalog@3 --house open-default@3              schema, cross-references, probes, phrasings, notes, parameters
specfirst catalog --roundtrip --house open-default@3                      decisions to statements to decisions
specfirst catalog --sources --house open-default@3                        the cited files and texts, on the fetch cache
specfirst catalog --yamaa --run --house open-default@3                    compile every alternative; yamaa check; build a tiny study
specfirst catalog --tables --house open-default@3                         compile every alternative; ARS schema and layouts
specfirst gate std-2c1                                                    all of the above with the checks of the versions
```

This version is frozen: a change is a new version, `catalog@4`, with its
own `migration.yaml` and backlog records (ADR-020, decision 4).
