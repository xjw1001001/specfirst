# House standard open-default@5

The conventions that hold for a study where its protocol and SAP are silent
(PLAN.md sections 5.2 and 13.4), built from public standards only.
Version 5 of the house, for `catalog@5` (ADR-051), built by catalog-5a and
frozen on 2026-12-23; a change is a new version, `open-default@6`.
Version 4 (`open-default@4`, for `catalog@4`) was frozen on
2026-12-14 (ADR-029), version 3 (`open-default@3`, for `catalog@3`) on
2026-12-05 (ADR-024), version 2 (`open-default@2`, for `catalog@2`) on
2026-11-21 (ADR-020); version 1 was delivered by std-1 and accepted by the
owner at node N1 with `catalog@1` (2026-11-17; ADR-004).

| File | Holds |
| --- | --- |
| `STANDARD.md` | the citable standards document: every default as a statement of the standard form with its anchor. Rendered by `specfirst house --write`; never edited by hand |
| `defaults.yaml` | the defaults: per entry, or per entry and table family, the alternative, its slot values and its source |
| `house.yaml` | the manifest: the catalog version it needs, the parent specs with the order of their output variables, the templates |
| `adam/adsl.yaml`, `adae.yaml`, `advs.yaml` | parent yamaa specs: what no decision changes. A compiled study spec names one as its parent and includes one fragment per decision |
| `ars/common.yaml`, `ars/<family>.yaml` | ARS templates: analysis sets and methods, then groupings, data subsets, analyses and the output of each table family |
| `layout/<family>.yaml` | layout templates in layout spec v0 (ADR-003 and its amendment of std-2c; ADR-024, decision 4) |

The defaults are in `defaults.yaml`, not in the catalog (ADR-020).
A decision taken from this standard has the status `default`, the source
`house_default` (a record of version 1 has a source where version 0 has a
class; ADR-024, 2a), and cites `doc:house#<anchor>`.

Names follow ADaMIG 1.3 and OCCDS 1.1 for variables and the CDISC ARS v1
example "Common Safety Displays" for analyses. A column whose name starts
with an underscore is a working value: it is not written to the dataset.
