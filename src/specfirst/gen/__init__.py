"""The generator of Tier A studies (PLAN.md section 6).

    design.py     the design model: what design.yaml holds, its features
    pgfix.py      the archetype PG-FIX: preset, ranges, sampler (stage S1)
    rng.py        seeded random streams that do not depend on a library version
    subjects.py   the subject process: latent truth per subject (stage S2)
    probes.py     probe recipes: plant them, find them again in SDTM (stage S3)
    sdtm.py       SDTM domains from the latent truth (stage S4)
    datasetjson.py, define.py   Dataset-JSON 1.1 and Define-XML 2.1 writers
    study.py      one study folder: visible data, twin, probes.jsonl, manifest
    gate.py       the checks of the gate gen-1a
    scopes.py     the scope of a kit (the slice or m1) and its vector by (entry, unit)
    decisions.py  the decisions of a study, sampled within the house standard (stage S1)
    gold.py       gold from decisions: specs, ADaM, results, grid, graph (stage S5)
    display.py    the grid of a compiled house layout (layout draft 0)
    reference.py  the reference of a generated study: the output calculated by hand
    verify.py     the properties P2, P3 and P4 of a kit (stage S7)
    kits.py       one kit: data, decisions, gold, twin, manifest; P1; splits
    gate2.py      the checks of the gate gen-2a
    documents.py  protocol and SAP, standard and natural form; tiers; oracle (stage S6)
    natural.py    the natural form: the store of model text, slot and read-back checks
    gate3.py      the checks of the gate gen-3a

Everything here is a pure function of the generator version, the design, the
decision vector and the seed (rule R4; the vector itself is drawn from the
design and the seed, before the data): no clock, no unseeded randomness,
sorted outputs.
"""

# The version of the generator. Change it whenever the same design and seed
# would give other bytes; every generated file names it. gen-2b.1: the decisions of a
# kit come first and its probes are planted for them (ADR-023); catalog-2c.2 before it.
# gen-2b.2: the findings H1 to H3 of the review of gen-2b (slot pairs claimed, a baseline
# value before the month of a partial first dose, an event of the subject who misses the
# visits). std-2c2.1: version 3 of the standard (catalog@3): the entry ae.teae.no_start, the
# alternative trt.end.source/last_ex_record_end_else_disposition and their probes; no
# alternative that reads a domain the generator does not write (QS). read-2b.1: every kit
# holds a person's standard inputs, inputs/person/ (specfirst.gen.person; issue #51, ADR-031).
# gen-1b.1: one bump shared by gen-1b (ADR-048 decision 8) and gen-3b (ADR-049), made by the
# part that reaches main first; in gen-3b the natural documents of a kit are drawn from the
# phrasing families of the template store, and a sealed kit from the held-out family alone.
# catalog-4d2.1: one bump for the move to version 4 (catalog-4d, part 4d2), shared with
# GENERATOR_M1: the rule of every kit's oracle file names the three cases of an ask (ADR-030,
# amendment), and from catalog@4 the stated design in kit.yaml with its consistency plant,
# the ambiguous wording of the tier ask, the stamp of the gold grids and the labels of the
# gold ADaM; a kit of version 3 changes in its version and its oracle rule only.
GENERATOR = "catalog-4d2.1"
# The version of the generator for a study of the scope m1 (every table family of M1,
# docs/decisions/ADR-048.md, decision 8): the files of such a study name it, and a change
# that reaches only m1 studies changes it alone, so the slice kits and the kept dry run of
# read-2a keep their bytes. gen-1b.1: the first. gen-2c.1: what stopped the first writing
# of the m1 kits of gen-2c (ADR-048, amendment of gen-2c): the method count.records, a
# variant the engines do not compute counted apart in P4, the cells P2 accepts at an exact
# half counted in kit.yaml, and the three defects of a3105d6; with what stopped the third
# writing, before any of it left the track: the shell check of a level's subjects and
# events, five columns of ADVS for conformance, three rows of REACHES_M1 for the vital
# signs table and the parts of three probes of the slice for it; and the documents of
# gen-3b (its phrasing families by split and documents.home_of), merged into track/gen
# before any kit of the scope m1 left it. catalog-4d2.1: GENERATOR's bump of catalog-4d.
GENERATOR_M1 = "catalog-4d2.1"


def version(design: dict) -> str:
    """The version of the generator that a study of this design names: `GENERATOR_M1` for
    a design of the scope m1 (`design.yaml` field `scope`), else `GENERATOR`."""
    return GENERATOR_M1 if design.get("scope") == "m1" else GENERATOR
