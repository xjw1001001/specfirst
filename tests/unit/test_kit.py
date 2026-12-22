"""Kits: the manifest, assembling from the fetch cache, and what may be in git."""

from __future__ import annotations

import json
import re

import pytest
import toy_kit
import yaml

from specfirst import kit as kits
from specfirst import sources

SHA = "a" * 64


def manifest(**changes) -> dict:
    data = {
        "kit": 0, "id": "demo", "title": "Demo", "tier": "C",
        "pins": {"engines": {"yamaa": "0.7.0"}, "sources": {"p7": "b" * 40}},
        "build": {"project": "gold/spec/project.yaml", "sdtm": "inputs/data/sdtm",
                  "reference": "gold/reference/adam"},
        "documents": [{"id": "sap", "file": "inputs/docs/sap.pdf", "cited_as": ["x/SAP.pdf"]}],
        "files": [
            {"path": "gold/spec/project.yaml", "source": "p7", "from": "a/project.yaml",
             "sha256": SHA},
            {"path": "inputs/data/sdtm/dm.parquet", "source": "p7", "from": "a/dm.parquet",
             "sha256": SHA},
            {"path": "gold/reference/adam/adsl.parquet", "source": "p7", "from": "a/adsl.parquet",
             "sha256": SHA},
            {"path": "inputs/docs/sap.pdf", "source": "p7", "from": "a/SAP.pdf", "sha256": SHA},
        ],
    }
    data.update(changes)
    return data


def test_valid_manifest():
    kit = kits.parse_kit(manifest())
    assert (kit.id, kit.tier, kit.sdtm, kit.claims) == ("demo", "C", "inputs/data/sdtm", None)
    assert kit.document("x/SAP.pdf").id == "sap" and kit.document("unknown.pdf") is None
    assert kit.trace_gaps == {}


def with_file(**changes):
    entry = {"path": "inputs/docs/new.pdf", "source": "p7", "from": "a/new.pdf", "sha256": SHA}
    entry.update(changes)
    return manifest(files=[*manifest()["files"], entry])


@pytest.mark.parametrize(
    ("data", "message"),
    [
        (manifest(kit=1), "manifest format"),
        (manifest(tier="Z"), "tier"),
        (manifest(id="Demo Kit"), "id: must match"),
        (manifest(pins={"engines": {}, "sources": {"p7": "b" * 40}}), "pins.engines"),
        (manifest(pins={"engines": {"yamaa": "0.7.0"}, "sources": {"p7": "main"}}), "40 lower"),
        (with_file(path="docs/new.pdf"), "must be under one of"),
        (with_file(path="../outside.pdf"), "must be relative"),
        (with_file(path="inputs/docs/sap.pdf"), "listed twice"),
        (with_file(sha256="123"), "64 lower-case hex"),
        (with_file(source="other"), "no commit under pins.sources"),
        (with_file(**{"from": "/etc/passwd"}), "'from' must be relative"),
        (manifest(documents=[{"id": "sap", "file": "inputs/docs/gone.pdf"}]), "not in the list"),
        (manifest(build={"project": "gold/spec/none.yaml", "sdtm": "inputs/data/sdtm",
                         "reference": "gold/reference/adam"}), "build.project"),
        (manifest(build={"project": "gold/spec/project.yaml", "sdtm": "gold/reference/adam",
                         "reference": "gold/reference/adam"}), "belong under inputs/"),
        (manifest(trace_gaps={"adam:ADSL.X": ""}), "trace_gaps"),
        (manifest(files=[]), "lists no file"),
    ],
)
def test_manifest_problems_are_reported(data, message):
    with pytest.raises(kits.KitError, match=message):
        kits.parse_kit(data)


def test_the_pilot_kit_is_pinned_like_the_sources(root):
    kit = kits.load_kit(root, "cdiscpilot01")
    assert kit.tier == "C" and len(kit.files) == 70
    manifest_of_sources = sources.load_manifest(sources.manifest_path(root))
    assert kits.pin_problems(kit, manifest_of_sources) == []
    # 64 files of Pilot 7; the ARS example, the schema of the ARS model and the example's
    # table shells from CDISC (the review of real-3a, F1); the CSR of Pilot 6, the
    # reference of the efficacy grids (real-5a).
    assert sorted(entry.path for entry in kit.files if entry.source == "ars") == [
        "gold/reference/shells/AE_Summary_Table_Shell.pdf",
        "gold/reference/shells/Vitals_Obs_ChgBaseline_Table_Shell.pdf",
        "gold/reference/shells/Vitals_Obs_ChgBaseline_Table_Shell_vertical.pdf",
        "gold/spec/ars/ars_ldm.schema.json", "gold/spec/ars/common-safety-displays.json"]
    shells = {display.output: display.shell for spec in kit.results for display in spec.displays
              if display.shell}
    assert shells == {
        "Out14-3-1-1": "gold/reference/shells/AE_Summary_Table_Shell.pdf",
        "Out14-3-3-1a": "gold/reference/shells/Vitals_Obs_ChgBaseline_Table_Shell.pdf",
        "Out14-3-3-1b": "gold/reference/shells/Vitals_Obs_ChgBaseline_Table_Shell_vertical.pdf"}
    assert {entry.source for entry in kit.files} == {"p7", "ars", "p6"}
    assert [entry.path for entry in kit.files if entry.source == "p6"] == [
        "gold/reference/csr/CSR.pdf"]
    inputs = [entry.path for entry in kit.files if entry.path.startswith("inputs/")]
    assert len(inputs) == 26  # 22 SDTM datasets, their Define-XML, and 3 documents
    # No reference data, specification or claim is among the inputs.
    assert not any("adam" in path and path.endswith(".parquet") for path in inputs)
    assert [doc.id for doc in kit.documents] == ["sap", "dataguide", "define-adam", "define-sdtm"]
    # The ARS example is the file PLAN.md appendix A pins by its hash.
    example = next(entry for entry in kit.files if entry.path.endswith("displays.json"))
    assert example.sha256 in {pin.sha256 for pin in manifest_of_sources.files}
    # The fourth entry holds the ADSL tables of the CSR (real-4a, merged into track/real4),
    # the fifth the AE and concomitant medication tables (real-4b), the sixth the statistics
    # by visit (real-4c), the seventh the laboratory tables (real-4d); the eighth the other
    # efficacy tables by analysis of covariance and the ninth the laboratory shift tables with
    # a CMH test (real-5).
    assert [spec.id for spec in kit.results] == ["common-safety-displays", "efficacy-adas",
                                                 "efficacy-cibic", "csr-real-4a", "csr-real-4b",
                                                 "csr-real-4c", "csr-real-4d", "csr-real-5c",
                                                 "csr-real-5d"]
    assert kit.results[0].ars == example.path and kit.exceptions == (
        "gold/exceptions.yaml", *(f"gold/exceptions/csr-real-4{part}.yaml" for part in "abcd"),
        "gold/exceptions/csr-real-5c.yaml", "gold/exceptions/csr-real-5d.yaml")
    assert all((root / "kits" / "cdiscpilot01" / name).is_file() for name in kit.exceptions)
    # real-5a: the reporting event is our own file; each grid has its CSR table.
    efficacy = kit.results[1]
    assert efficacy.ars == "gold/events/efficacy-adas.json" and efficacy.ars in kit.own_files()
    assert [(d.output, d.reference.page, d.reference.table) for d in efficacy.displays] == [
        ("Out14-3-01", 49, "14-3.01"), ("Out14-3-03", 51, "14-3.03"),
        ("Out14-3-05", 53, "14-3.05"), ("Out14-3-11", 59, "14-3.11")]
    # real-5b: CIBIC+ in an event of its own.
    cibic = kit.results[2]
    assert cibic.ars == "gold/events/efficacy-cibic.json" and cibic.ars in kit.own_files()
    assert [(d.output, d.reference.page, d.reference.table) for d in cibic.displays] == [
        ("Out14-3-13", 61, "14-3.13")]
    # real-4a: the ADSL tables of the CSR in an event of their own, with their own records.
    adsl = kit.results[3]
    assert adsl.ars == "gold/events/csr-real-4a.json" and adsl.ars in kit.own_files()
    assert [(d.output, d.reference.page, d.reference.table) for d in adsl.displays] == [
        ("Out14-1-01", 43, "14-1.01"), ("Out14-1-02", 44, "14-1.02"),
        ("Out14-1-03", 45, "14-1.03"), ("Out14-2-01", 46, "14-2.01"),
        ("Out14-4-01", 62, "14-4.01")]
    # real-4b: the AE tables by organ class and term and the concomitant medications, in an
    # event of their own on ADAE and ADCM, a dataset of our own, with their own records.
    ae_cm = kit.results[4]
    assert ae_cm.ars == "gold/events/csr-real-4b.json" and ae_cm.ars in kit.own_files()
    assert [(d.output, d.reference.page, d.reference.table) for d in ae_cm.displays] == [
        ("Out14-5-01", 63, "14-5.01"), ("Out14-5-02", 79, "14-5.02"),
        ("Out14-7-04", 149, "14-7.04")]
    # real-4c: ADAS-Cog over time, the vital signs and the weight at the end of treatment,
    # in an event of their own on ADQSADAS and ADVSEOT, a dataset of our own, with their own
    # records.
    by_visit = kit.results[5]
    assert by_visit.ars == "gold/events/csr-real-4c.json" and by_visit.ars in kit.own_files()
    assert [(d.output, d.reference.page, d.reference.table) for d in by_visit.displays] == [
        ("Out14-3-10", 58, "14-3.10"), ("Out14-7-01", 139, "14-7.01"),
        ("Out14-7-02", 144, "14-7.02"), ("Out14-7-03", 148, "14-7.03")]
    # real-4d: the laboratory tables, in an event of their own on ADLBC and ADLBH, with their
    # own records; each table on pages of its own.
    lab = next(entry for entry in kit.results if entry.id == "csr-real-4d")
    assert lab.ars == "gold/events/csr-real-4d.json" and lab.ars in kit.own_files()
    assert [(d.output, d.reference.page, d.reference.last, d.reference.table)
            for d in lab.displays] == [("Out14-6-01", 80, 94, "14-6.01"),
                                       ("Out14-6-02", 95, 96, "14-6.02"),
                                       ("Out14-6-03", 97, 98, "14-6.03"),
                                       ("Out14-6-04", 99, 131, "14-6.04")]
    # real-5: the other efficacy tables by analysis of covariance, on ADQSCIBC, ADQSADAS
    # and ADNPIMN, a dataset of our own.
    models = next(entry for entry in kit.results if entry.id == "csr-real-5c")
    assert models.ars == "gold/events/csr-real-5c.json" and models.ars in kit.own_files()
    assert [(d.output, d.reference.page, d.reference.table) for d in models.displays] == [
        ("Out14-3-02", 50, "14-3.02"), ("Out14-3-04", 52, "14-3.04"),
        ("Out14-3-06", 54, "14-3.06"), ("Out14-3-07", 55, "14-3.07"),
        ("Out14-3-08", 56, "14-3.08"), ("Out14-3-09", 57, "14-3.09"),
        ("Out14-3-12", 60, "14-3.12")]
    # real-5: the laboratory shift tables, on ADLBC and ADLBH and on ADLBHYW, a dataset of
    # our own.
    shifts = next(entry for entry in kit.results if entry.id == "csr-real-5d")
    assert shifts.ars == "gold/events/csr-real-5d.json" and shifts.ars in kit.own_files()
    assert [(d.output, d.reference.page, d.reference.last, d.reference.table)
            for d in shifts.displays] == [("Out14-6-05", 132, 137, "14-6.05"),
                                          ("Out14-6-06", 138, None, "14-6.06")]
    # Issue #31: the records of the demographics and AE tables over the standard it names.
    assert kit.decisions == ("gold/decisions/efficacy.jsonl", "gold/decisions/safety.jsonl",
                             "gold/decisions/csr-real-4a.jsonl",
                             "gold/decisions/csr-real-4b.jsonl",
                             "gold/decisions/csr-real-4c.jsonl",
                             "gold/decisions/csr-real-4d.jsonl",
                             "gold/decisions/csr-real-5c.jsonl",
                             "gold/decisions/csr-real-5d.jsonl")
    assert set(kit.decisions) <= set(kit.own_files())
    # From catalog-4d (part 4d2) the pilot is on the default pair of version 4.
    assert kit.standard == ("catalog@4", "open-default@4")
    assert all((root / "kits" / "cdiscpilot01" / name).is_file() for name in kit.own_files())


def test_the_own_files_of_the_pilot_kit_can_be_read(root):
    """The exceptions file and the layouts of the pilot are read as a build reads them. An edit
    that joined two entries of the exceptions file passed the unit suite (real-3); only the
    tests that need the fetch cache read the file."""
    from specfirst.machine import kitexceptions
    from specfirst.machine import layout as layouts

    kit = kits.load_kit(root, "cdiscpilot01")
    folder = root / "kits" / "cdiscpilot01"
    listed = kitexceptions.results_entries(folder, kit.exceptions)
    formats = kitexceptions.formats(folder, kit.exceptions)
    cells = kitexceptions.cells(folder, kit.exceptions)
    assert set(listed) == {"common-safety-displays"} and len(listed["common-safety-displays"]) == 25
    assert set(formats) == {"common-safety-displays"}
    kinds = [entry["proof"]["kind"] for entry in formats["common-safety-displays"].values()]
    assert (kinds.count("not_its_own_pattern"), kinds.count("half_in_floating_error")) == (120, 4)
    assert set(cells) <= {d.output for spec in kit.results for d in spec.displays}
    outputs = [layouts.read(folder / d.layout).output for spec in kit.results
               for d in spec.displays]
    assert outputs == [d.output for spec in kit.results for d in spec.displays]
    # Issues #43 and #39 (ADR-032): the entries of the texts, the reference records, the
    # sign-offs and the log of re-pins, as a check reads them.
    from specfirst.machine import accepted, references

    with_reference = [d.output for spec in kit.results for d in spec.displays
                      if d.reference is not None]
    texts = kitexceptions.texts(folder, kit.exceptions)
    assert set(texts) <= set(with_reference)
    assert accepted.load(root, kit.accepted).label == kit.accepted == "accepted@1"
    assert [record.output for record in kit.references] == sorted(with_reference)
    assert {(d.reference.engine, d.reference.release) for spec in kit.results
            for d in spec.displays if d.reference is not None} == {("SAS", "not stated")}
    signed, wrong = references.read_jsonl(folder / kit.signoffs, references.SIGNOFF_KEYS,
                                          "a sign-off")
    assert wrong == [] and {line["reference"] for line in signed} <= set(with_reference)
    assert {line["role"] for line in signed} <= set(references.ROLES)
    logged, wrong = references.read_jsonl(folder / kit.reference_log, references.LOG_KEYS,
                                          "a line of the log")
    assert wrong == []
    assert {line["output"]: line["now"] for line in logged} == {
        record.output: record.as_dict() for record in kit.references}


def with_results(**changes) -> dict:
    files = [*manifest()["files"],
             {"path": "gold/spec/ars/event.json", "source": "p7", "from": "a/event.json",
              "sha256": SHA}]
    entry = {"id": "event", "ars": "gold/spec/ars/event.json"}
    entry.update(changes)
    return manifest(files=files, results=[entry])


def test_result_sets_and_the_exceptions_file_of_a_kit():
    kit = kits.parse_kit(with_results(binding={"options": {"summary.continuous": {
        "quantile_definition": "sas5"}}}))
    assert kit.results == (kits.ResultSet("event", "gold/spec/ars/event.json", None, "USUBJID", {
        "options": {"summary.continuous": {"quantile_definition": "sas5"}}}),)
    assert kit.exceptions == ()
    build = {**manifest()["build"], "exceptions": "gold/exceptions.yaml"}
    assert kits.parse_kit(manifest(build=build)).exceptions == ("gold/exceptions.yaml",)
    for data, message in (
        (with_results(ars="gold/spec/ars/none.json"),
         "ars 'gold/spec/ars/none.json' is neither in"),
        (with_results(schema="gold/spec/ars/schema.json"), "schema 'gold/spec/ars/schema.json'"),
        (with_results(id="Event 1"), "'id' must match"),
        (with_results(binding={"methods": {}}), "'binding' may hold 'operations' and 'options'"),
        (with_results(subject_key=""), "'subject_key' must name a column"),
        (with_results(engine="r"), "unknown key engine"),
        (manifest(build={**build, "exceptions": "gold/spec/exceptions.yaml"}),
         "must be a file of our own under gold/"),
        (manifest(build={**build, "exceptions": "exceptions.yaml"}), "under gold/"),
    ):
        with pytest.raises(kits.KitError, match=message):
            kits.parse_kit(data)
    twice = with_results()
    twice["results"].append(dict(twice["results"][0]))
    with pytest.raises(kits.KitError, match="id 'event' is used twice"):
        kits.parse_kit(twice)


def test_an_event_of_our_own_a_csr_reference_and_decision_records():
    """real-5a (ADR-015): our own reporting event, a CSR table per output, decisions."""
    files = [*manifest()["files"], {"path": "gold/reference/csr/CSR.pdf", "source": "p7",
                                    "from": "a/CSR.pdf", "sha256": SHA}]
    build = {**manifest()["build"], "decisions": "gold/decisions/d.jsonl"}

    def made(**output) -> dict:
        entry = {"id": "eff", "ars": "gold/events/eff.json",
                 "outputs": [{"id": "Out1", "layout": "gold/layout/Out1.yaml", **output}]}
        return manifest(files=files, build=build, results=[entry])

    kit = kits.parse_kit(made(reference={"csr": "gold/reference/csr/CSR.pdf", "page": 49,
                                         "table": "14-3.01"}))
    assert kit.results[0].displays[0].reference == kits.CsrTable(
        "gold/reference/csr/CSR.pdf", 49, "14-3.01")
    assert kit.own_files() == ["gold/decisions/d.jsonl", "gold/events/eff.json",
                               "gold/layout/Out1.yaml"]
    assert kits.parse_kit(made()).results[0].displays[0].reference is None
    for data, message in (
        (made(reference={"csr": "gold/reference/csr/other.pdf", "page": 49, "table": "1"}),
         "a reference names the 'csr'"),
        (made(reference={"csr": "gold/reference/csr/CSR.pdf", "page": 0, "table": "1"}),
         "a reference names the 'csr'"),
        (made(reference={"csr": "gold/reference/csr/CSR.pdf", "page": 1}),
         "a reference names the 'csr'"),
        (made(note="x"), "may name its 'reference'"),
        (manifest(files=files, build={**build, "decisions": "gold/spec/d.jsonl"}),
         "build.decisions: must be a file of our own"),
        (manifest(files=files, results=[{"id": "eff", "ars": "gold/reference/csr/eff.json"}]),
         "is neither in the list of files nor a file of our own"),
    ):
        with pytest.raises(kits.KitError, match=message):
            kits.parse_kit(data)


def test_decision_files_and_the_standard_of_a_kit():
    """Issue #31 (ADR-022): a list of decision files, and the catalog and house it names."""
    files = [*manifest()["files"]]
    build = {**manifest()["build"], "decisions": ["gold/decisions/a.jsonl",
                                                  "gold/decisions/b.jsonl"]}
    kit = kits.parse_kit(manifest(files=files, build=build,
                                  standard={"catalog": "catalog@2", "house": "open-default@2"}))
    assert kit.decisions == ("gold/decisions/a.jsonl", "gold/decisions/b.jsonl")
    assert kit.standard == ("catalog@2", "open-default@2")
    assert set(kit.decisions) <= set(kit.own_files())
    # One file, as before; no standard.
    one = kits.parse_kit(manifest(build={**build, "decisions": "gold/decisions/a.jsonl"}))
    assert (one.decisions, one.standard) == (("gold/decisions/a.jsonl",), None)
    for data, message in (
        (manifest(build={**build, "decisions": ["gold/decisions/a.jsonl",
                                                "gold/decisions/a.jsonl"]}), "each once"),
        (manifest(build={**build, "decisions": []}), "or a list of such files"),
        (manifest(build={**build, "decisions": ["gold/spec/a.jsonl"]}), "a file of our own"),
        (manifest(standard={"catalog": "catalog@2"}), "names the 'catalog' and the 'house'"),
        (manifest(standard={"catalog": "open-default@2", "house": "open-default@2"}),
         "names the 'catalog' and the 'house'"),
        (manifest(standard={"catalog": "catalog@two", "house": "open-default@2"}),
         "names the 'catalog' and the 'house'"),
    ):
        with pytest.raises(kits.KitError, match=message):
            kits.parse_kit(data)


def test_the_sockets_file_of_a_kit():
    """std-2a (ADR-025): the sockets of the check by result, a file of our own under gold/
    that no other file of the manifest names."""
    build = {**manifest()["build"], "decisions": ["gold/decisions/a.jsonl"],
             "exceptions": "gold/exceptions.yaml"}
    kit = kits.parse_kit(manifest(build={**build, "sockets": "gold/sockets.yaml"}))
    assert kit.sockets == "gold/sockets.yaml" and "gold/sockets.yaml" in kit.own_files()
    assert kits.parse_kit(manifest(build=build)).sockets is None
    for sockets in ("gold/spec/sockets.yaml", "sockets.yaml", "gold/decisions/a.jsonl",
                    "gold/exceptions.yaml"):
        with pytest.raises(kits.KitError, match="build.sockets: must be a file of our own"):
            kits.parse_kit(manifest(build={**build, "sockets": sockets}))


@pytest.fixture
def toy(tmp_path, root, monkeypatch):
    pytest.importorskip("pyarrow")
    monkeypatch.delenv("SPECFIRST_CACHE", raising=False)
    return toy_kit.make(tmp_path, root, engine_version="0.0.0")


def test_assemble_copies_exactly_the_pinned_files(toy):
    kit = kits.load_kit(toy, "toy")
    dest = kits.assembled_dir(toy, "toy")
    assert kits.assemble(toy, kit) == []
    found = {p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file()}
    assert found == kit.paths() | {"kit.yaml"}
    assert kits.verify_assembled(kit, dest) == []
    lines: list[str] = []
    assert kits.run_assemble(toy, "toy", lines.append) == 0
    assert "10 files match their pinned SHA-256 (4 inputs, 6 gold)" in lines[-1]


def test_a_changed_source_file_is_refused(toy):
    kit = kits.load_kit(toy, "toy")
    (toy / "third_party/cache/toy/docs/sap.md").write_text("changed\n", encoding="ascii")
    problems = kits.assemble(toy, kit)
    assert problems == ["inputs/docs/sap.md: toy:docs/sap.md does not have the pinned SHA-256"]
    assert not (kits.assembled_dir(toy, "toy") / "inputs/docs/sap.md").exists()
    lines: list[str] = []
    assert kits.run_assemble(toy, "toy", lines.append) == 1


def test_a_missing_source_file_is_refused(toy):
    kit = kits.load_kit(toy, "toy")
    (toy / "third_party/cache/toy/data/sdtm/dm.parquet").unlink()
    assert kits.assemble(toy, kit) == [
        "inputs/data/sdtm/dm.parquet: toy:data/sdtm/dm.parquet is not in the fetch cache"
    ]


def test_a_stray_or_changed_file_in_the_assembled_kit_is_found(toy):
    kit = kits.load_kit(toy, "toy")
    dest = kits.assembled_dir(toy, "toy")
    assert kits.assemble(toy, kit) == []
    (dest / "inputs/docs/leaked-gold.md").write_text("gold\n", encoding="ascii")
    (dest / "gold/claims/adsl-claims.json").write_text("{}\n", encoding="ascii")
    assert kits.verify_assembled(kit, dest) == [
        "gold/claims/adsl-claims.json: SHA-256 is not the pinned one",
        "inputs/docs/leaked-gold.md: not in the manifest",
    ]
    # Assembling again restores the changed file and still reports the stray one.
    assert kits.assemble(toy, kit) == ["inputs/docs/leaked-gold.md: not in the manifest"]


def test_a_pin_that_differs_from_sources_yaml_is_a_problem(toy):
    kit = kits.load_kit(toy, "toy")
    path = toy / "third_party/sources.yaml"
    path.write_text(path.read_text("ascii").replace(toy_kit.COMMIT, "f" * 40), "ascii")
    problems = kits.assemble(toy, kit)
    assert len(problems) == 1 and "sources.yaml pins " + "f" * 40 in problems[0]


def test_lock_rewrites_the_hashes_and_keeps_the_head(toy):
    path = kits.manifest_path(toy, "toy")
    before = path.read_text("ascii")
    assert kits.lock(toy, "toy") == []
    assert path.read_text("ascii") == before
    (toy / "third_party/cache/toy/docs/sap.md").write_text("a new plan\n", encoding="ascii")
    assert kits.lock(toy, "toy") == ["inputs/docs/sap.md"]
    after = path.read_text("ascii")
    assert after != before and after.startswith("# A made-up kit for the tests.\n")
    assert kits.assemble(toy, kits.load_kit(toy, "toy")) == []


def test_files_block_is_valid_yaml_and_sorted():
    entries = [kits.KitFile("inputs/b c.txt", "p7", "x/b c.txt", SHA),
               kits.KitFile("inputs/a.txt", "p7", "x/a.txt", SHA)]
    data = yaml.safe_load(kits.files_block(entries))
    assert [entry["path"] for entry in data["files"]] == ["inputs/a.txt", "inputs/b c.txt"]
    assert data["files"][1]["from"] == "x/b c.txt"


def test_study_data_and_documents_may_not_be_in_git(toy, root):
    # The made-up kit is tier A in one checkout and tier C in another.
    assert kits.tracked_data_problems(toy, ["kits/toy/kit.yaml", "kits/toy/data/dm.parquet"]) == []
    as_real = toy_kit.make(toy / "real", root, tier="C", engine_version="0.0.0")
    problems = kits.tracked_data_problems(
        as_real,
        ["kits/toy/kit.yaml", "kits/toy/README.md", "kits/toy/inputs/data/sdtm/dm.parquet",
         "docs/CSR.pdf", "src/specfirst/cli.py", "kits/README.md"],
    )
    assert problems == [
        "kits/toy/inputs/data/sdtm/dm.parquet: a tier C kit folder holds kit.yaml, README.md "
        "and the files of our own its manifest names (the exceptions, the layouts), nothing "
        "else",
        "docs/CSR.pdf: study data or a study document in git",
    ]


def test_a_new_kit_is_covered_without_naming_it_anywhere(toy, root):
    """Issue #55: the check takes the kit from the path, so a kit added later on a new
    source is held to the rule from its first commit, and a folder under kits/ without
    a manifest cannot hold anything."""
    real = toy_kit.make(toy / "real", root, tier="C", engine_version="0.0.0")
    second = real / "kits/pvadam01"
    second.mkdir()
    (second / "kit.yaml").write_text(
        (real / "kits/toy/kit.yaml").read_text("ascii").replace("id: toy", "id: pvadam01", 1),
        encoding="ascii")
    kept = "nothing else"
    assert kits.tracked_data_problems(real, [
        "kits/pvadam01/kit.yaml", "kits/pvadam01/README.md",
        "kits/pvadam01/gold/reference/adam/adsl.parquet", "kits/pvadam01/notes.txt",
    ]) == [
        "kits/pvadam01/gold/reference/adam/adsl.parquet: a tier C kit folder holds kit.yaml, "
        "README.md and the files of our own its manifest names (the exceptions, the "
        f"layouts), {kept}",
        "kits/pvadam01/notes.txt: a tier C kit folder holds kit.yaml, README.md and the "
        f"files of our own its manifest names (the exceptions, the layouts), {kept}",
    ]
    # A folder that has no manifest yet: said once, and each of its files is refused.
    problems = kits.tracked_data_problems(real, ["kits/later/data/dm.csv", "kits/later/x.md"])
    assert len(problems) == 3
    assert problems[0].startswith("kits/later: no usable kit.yaml")
    assert all("a tier ? kit folder holds" in line for line in problems[1:])


def test_a_kit_folder_may_hold_the_exceptions_file_its_manifest_names(toy, root):
    real = toy_kit.make(toy / "real", root, tier="C", engine_version="0.0.0")
    manifest_file = real / "kits/toy/kit.yaml"
    text = manifest_file.read_text("ascii")
    names = ["kits/toy/kit.yaml", "kits/toy/gold/exceptions.yaml", "kits/toy/gold/other.yaml"]
    # Not named by the manifest: refused like any other file.
    assert len(kits.tracked_data_problems(real, names)) == 2
    manifest_file.write_text(text.replace(
        "  claims: gold/claims\n", "  claims: gold/claims\n  exceptions: gold/exceptions.yaml\n"),
        encoding="ascii")
    problems = kits.tracked_data_problems(real, names)
    assert len(problems) == 1 and problems[0].startswith("kits/toy/gold/other.yaml:")
    # Assembling copies it next to the manifest, and fails when it is not there.
    kit = kits.load_kit(real, "toy")
    assert kits.assemble(real, kit) == [
        "gold/exceptions.yaml: named by the manifest, but not in kits/toy/"]
    (real / "kits/toy/gold").mkdir()
    (real / "kits/toy/gold/exceptions.yaml").write_text("exceptions: 0\nresults: {}\n", "ascii")
    assert kits.assemble(real, kit) == []
    assert (kits.assembled_dir(real, "toy") / "gold/exceptions.yaml").is_file()


def test_study_data_under_another_name_or_suffix_is_found(toy, root):
    """The cases a list of suffixes misses (review of real-1, finding F5)."""
    import shutil

    real = toy_kit.make(toy / "real", root, tier="C", engine_version="0.0.0")
    cache = real / "third_party/cache/toy"
    (real / "tests/data").mkdir(parents=True)
    (real / "docs").mkdir()
    # A pinned claims file and a pinned document, committed under other names.
    shutil.copyfile(cache / "review/adsl-claims.json", real / "tests/data/expected.json")
    shutil.copyfile(cache / "docs/sap.md", real / "docs/notes.txt")
    # The Define-XML, edited, so that no hash matches.
    define = (cache / "define/define-sdtm.xml").read_text("ascii").replace("AGE", "AGEX")
    (real / "docs/define.xml").write_text(define, encoding="ascii")
    (real / "docs/layout.xml").write_text("<svg></svg>\n", encoding="ascii")
    (real / "docs/own.json").write_text('{"ours": true}\n', encoding="ascii")
    names = ["tests/data/expected.json", "docs/notes.txt", "docs/define.xml", "docs/layout.xml",
             "docs/own.json", "data/adsl.rds", "data/dm.feather", "data/adsl.TSV",
             "kits/toy/kit.yaml"]
    assert kits.tracked_data_problems(real, names) == [
        "tests/data/expected.json: byte for byte gold/claims/adsl-claims.json of kit toy, "
        "which stays in the fetch cache",
        "docs/notes.txt: byte for byte inputs/docs/sap.md of kit toy, which stays in the "
        "fetch cache",
        "docs/define.xml: a Define-XML or other ODM file in git",
        "data/adsl.rds: study data or a study document in git",
        "data/dm.feather: study data or a study document in git",
        "data/adsl.TSV: study data or a study document in git",
    ]
    # A known limit: a document retyped or converted is not seen.
    (real / "docs/sap-retyped.txt").write_text("Subjects are grouped by age.\n", encoding="ascii")
    assert kits.tracked_data_problems(real, ["docs/sap-retyped.txt"]) == []
    # A folder whose own manifest says tier A keeps its fixtures, but not a copy of a
    # pinned file and not a Define-XML (issue #55: the tier is the folder's own word).
    generated = real / "kits/gen01"
    (generated / "data").mkdir(parents=True)
    (generated / "kit.yaml").write_text(
        (real / "kits/toy/kit.yaml").read_text("ascii").replace("id: toy", "id: gen01", 1)
        .replace("tier: C", "tier: A", 1), encoding="ascii")
    shutil.copyfile(cache / "docs/sap.md", generated / "data/sap.md")
    (generated / "data/define.xml").write_text(define, encoding="ascii")
    (generated / "data/dm.parquet").write_bytes(b"PAR1 of our own")
    assert kits.tracked_data_problems(real, [
        "kits/gen01/kit.yaml", "kits/gen01/data/sap.md", "kits/gen01/data/define.xml",
        "kits/gen01/data/dm.parquet"]) == [
        "kits/gen01/data/sap.md: byte for byte inputs/docs/sap.md of kit toy, which stays in "
        "the fetch cache",
        "kits/gen01/data/define.xml: a Define-XML or other ODM file in git",
    ]


def test_an_odm_file_is_found_by_its_root_element(toy, root):
    """Review of real-1, finding N5: another suffix, UTF-16, a long comment before the root."""
    real = toy_kit.make(toy / "real", root, tier="C", engine_version="0.0.0")
    define = (real / "third_party/cache/toy/define/define-sdtm.xml").read_text("ascii")
    define = define.replace("AGE", "AGEX")  # edited, so that no hash matches
    head, mark, rest = define.partition("<ODM>")
    assert mark
    docs = real / "docs"
    docs.mkdir()
    (docs / "define.txt").write_text(define, encoding="ascii")
    (docs / "define-utf16.xml").write_bytes(define.encode("utf-16"))
    (docs / "define-utf16-no-mark.dat").write_bytes(define.encode("utf-16-le"))
    (docs / "define-utf8-mark.xml").write_bytes(define.encode("utf-8-sig"))
    (docs / "define-late.xml").write_text(
        f"{head}<!-- {'x' * 70000} -->\n<!DOCTYPE ODM>\n{mark}{rest}", encoding="ascii")
    (docs / "define-prefixed.xml").write_text(
        define.replace("<ODM>", '<odm:ODM xmlns:odm="http://www.cdisc.org/ns/odm/v1.3">')
        .replace("</ODM>", "</odm:ODM>"), encoding="ascii")
    found = ["docs/define.txt", "docs/define-utf16.xml", "docs/define-utf16-no-mark.dat",
             "docs/define-utf8-mark.xml", "docs/define-late.xml", "docs/define-prefixed.xml"]
    # Not ODM files: text about one, an XML file that names ODM in a comment, another root.
    (docs / "about-odm.md").write_text("An ODM file starts like this:\n<ODM>\n", encoding="ascii")
    (docs / "layout.xml").write_text(
        '<?xml version="1.0"?>\n<!-- not <ODM> -->\n<svg></svg>\n', encoding="ascii")
    (docs / "odmlike.xml").write_text("<ODMX></ODMX>\n", encoding="ascii")
    others = ["docs/about-odm.md", "docs/layout.xml", "docs/odmlike.xml"]
    assert kits.tracked_data_problems(real, [*found, *others]) == [
        f"{name}: a Define-XML or other ODM file in git" for name in found]
    # A known limit: a compressed copy is not seen.
    import gzip

    (docs / "define.xml.gz").write_bytes(gzip.compress(define.encode("ascii"), mtime=0))
    assert kits.tracked_data_problems(real, ["docs/define.xml.gz"]) == []


def test_the_repository_tracks_no_study_data(root):
    from specfirst import asciicheck

    assert kits.tracked_data_problems(root, asciicheck.maintained_files(root)) == []


# ---- output identity, cuts and the features of the design (issue #38, ADR-033) -----------


def with_outputs(*outputs: dict, **changes) -> dict:
    return with_results(outputs=[{"layout": f"gold/layout/{item['id']}.yaml", **item}
                                 for item in outputs], **changes)


VITALS = ({"id": "Out-AE", "family": "tfl-ae-summary"},
          {"id": "Out-VS-a", "family": "tfl-vitals-by-visit",
           "variant": {"component": "horizontal"}},
          {"id": "Out-VS-b", "family": "tfl-vitals-by-visit",
           "variant": {"component": "vertical"}})


def test_an_output_of_a_kit_says_which_output_it_is():
    kit = kits.parse_kit(with_outputs(*VITALS))
    assert {name: one.id for name, one in kit.variants().items()} == {
        "Out-AE": "tfl-ae-summary",
        "Out-VS-a": "tfl-vitals-by-visit[component=horizontal]",
        "Out-VS-b": "tfl-vitals-by-visit[component=vertical]"}
    # A kit that names no family is read as before; its outputs have no variant.
    plain = kits.parse_kit(with_outputs({"id": "Out-AE"}))
    assert plain.variants() == {} and plain.displays()["Out-AE"].variant is None
    for outputs, message in (
        ((VITALS[0], {"id": "Out-VS-a"}), "every output names its 'family', or none does: "
                                          "Out-VS-a names none"),
        ((VITALS[0], {"id": "Out-2", "family": "tfl-ae-summary"}),
         "the outputs Out-2, Out-AE have one variant ID, tfl-ae-summary"),
        (({"id": "Out-AE", "family": "tfl-ae-summary", "variant": {"layout": "wide"}},),
         "output 'Out-AE': variant: unknown axis 'layout'"),
        (({"id": "Out-AE", "variant": {"cut": "final"}},), "output 'Out-AE': family None"),
        (({"id": "Out-AE", "family": "tfl-ae-summary", "component": "a"},),
         "may name its 'reference', its 'shell', its 'family' and its 'variant'"),
    ):
        with pytest.raises(kits.KitError, match=message):
            kits.parse_kit(with_outputs(*outputs))


def test_an_output_id_names_one_output_of_the_kit():
    twice = with_outputs(VITALS[0])
    second = {"id": "event-2", "ars": "gold/events/second.json",
              "outputs": [{"id": "Out-AE", "layout": "gold/layout/second.yaml",
                           "family": "tfl-ae-soc-pt"}]}
    twice["results"].append(second)
    with pytest.raises(kits.KitError, match="output 'Out-AE' is listed twice"):
        kits.parse_kit(twice)


def test_a_cut_of_a_kit_takes_every_component_of_a_table():
    kit = kits.parse_kit(with_outputs(*VITALS))
    assert [d.output for d in kits.cut(kit, ["Out-AE"])] == ["Out-AE"]
    assert [d.output for d in kits.cut(kit, ["Out-VS-b", "Out-VS-a"])] == ["Out-VS-a",
                                                                           "Out-VS-b"]
    # Planted: the cut that takes the first component of the family.
    with pytest.raises(kits.KitError, match="tfl-vitals-by-visit is one table in 2 components: "
                       "the cut takes Out-VS-a and leaves Out-VS-b"):
        kits.cut(kit, ["Out-AE", "Out-VS-a"])
    with pytest.raises(kits.KitError, match="the kit has no output Out-9"):
        kits.cut(kit, ["Out-9"])
    # A kit that does not say which output each is cannot be cut: the first component
    # would be taken for the table.
    silent = kits.parse_kit(with_outputs({"id": "Out-VS-a"}, {"id": "Out-VS-b"}))
    with pytest.raises(kits.KitError, match="its outputs name no 'family'"):
        kits.cut(silent, ["Out-VS-a"])


def test_the_features_of_the_design_are_facts_of_the_kit():
    stated = {"design.randomized": True, "design.always": True, "design.crossover": False}
    kit = kits.parse_kit(manifest(design={"features": stated}))
    assert kit.features == stated and list(kit.features) == sorted(stated)
    assert kits.parse_kit(manifest()).features is None
    # The other keys of the design record (ADR-030, decision 5) are read by
    # specfirst.kitdesign (tests/unit/test_kit_design.py); a record without features
    # states none.
    record = {"model": "parallel", "features": stated,
              "cites": [{"doc": "sap", "anchor": "3", "quote": "a parallel design"}],
              "arms": [{"code": "A", "name": "Arm A", "dose": 1, "unit": "mg"}]}
    assert kits.parse_kit(manifest(design=record)).features == stated
    assert kits.parse_kit(manifest(design={"model": "parallel"})).features is None
    # Planted: the features at the top of the manifest, where the issue's text put them.
    with pytest.raises(kits.KitError, match="features: the features of the design stand "
                                            "under design.features"):
        kits.parse_kit(manifest(features=stated))
    for wrong in ({}, {"design.randomized": "yes"}, ["design.randomized"], {1: True}):
        with pytest.raises(kits.KitError,
                           match="design.features: must map each design feature"):
            kits.parse_kit(manifest(design={"features": wrong}))
    with pytest.raises(kits.KitError, match="design: must be a mapping"):
        kits.parse_kit(manifest(design=[stated]))


def test_the_pilot_kit_says_which_output_each_is_and_states_its_design(root):
    from specfirst.compile import catalog as catalogs
    from specfirst.score import pilot

    kit = kits.load_kit(root, "cdiscpilot01")
    variants = kit.variants()
    assert len(variants) == len(kit.displays()) == 35
    assert {name: one.id for name, one in variants.items()} == {
        "Out14-1-1": "tfl-demographics",
        "Out14-3-1-1": "tfl-ae-summary",
        "Out14-3-2-1": "tfl-ae-soc-pt",
        "Out14-3-3-1a": "tfl-vitals-by-visit[component=horizontal]",
        "Out14-3-3-1b": "tfl-vitals-by-visit[component=vertical]",
        "Out14-3-01": "custom:efficacy-ancova[period=week-24]",
        "Out14-3-03": "custom:efficacy-ancova[period=week-8]",
        "Out14-3-05": "custom:efficacy-ancova[period=week-16]",
        "Out14-3-11": "custom:efficacy-mmrm",
        "Out14-3-13": "custom:efficacy-categorical",
        # real-4a: the ADSL tables of the CSR, each a family of its own.
        "Out14-1-01": "custom:populations",
        "Out14-1-02": "custom:disposition",
        "Out14-1-03": "custom:subjects-by-site",
        "Out14-2-01": "custom:csr-demographics[population=intent-to-treat]",
        "Out14-4-01": "custom:exposure",
        # real-4b: the CSR's AE tables in a family of their own (CDISC's example holds
        # tfl-ae-soc-pt), the serious events its subset; the concomitant medications.
        "Out14-5-01": "custom:csr-ae-soc-pt",
        "Out14-5-02": "custom:csr-ae-soc-pt[subset=serious]",
        "Out14-7-04": "custom:cm-class-ingredient",
        # real-4c: ADAS-Cog over time; the CSR's vital signs and weight at the end of
        # treatment, each a family of its own (CDISC's example holds tfl-vitals-by-visit).
        "Out14-3-10": "custom:efficacy-by-visit",
        "Out14-7-01": "custom:csr-vitals-eot",
        "Out14-7-02": "custom:csr-vitals-eot-change",
        "Out14-7-03": "custom:csr-weight-eot",
        # real-4d: the laboratory tables, each a family of its own.
        "Out14-6-01": "custom:csr-lab-summary",
        "Out14-6-02": "custom:csr-lab-frequency",
        "Out14-6-03": "custom:csr-lab-frequency[subset=change-from-previous-visit]",
        "Out14-6-04": "custom:csr-lab-shift",
        # real-5: CIBIC+ by analysis of covariance, a family of its own; the completers and
        # each sex, variants of the family of Table 14-3.01.
        "Out14-3-02": "custom:efficacy-ancova-cibic[period=week-24]",
        "Out14-3-04": "custom:efficacy-ancova-cibic[period=week-8]",
        "Out14-3-06": "custom:efficacy-ancova-cibic[period=week-16]",
        "Out14-3-07": "custom:efficacy-ancova[population=completers][period=week-24]",
        "Out14-3-08": "custom:efficacy-ancova[subset=male][period=week-24]",
        "Out14-3-09": "custom:efficacy-ancova[subset=female][period=week-24]",
        "Out14-3-12": "custom:efficacy-ancova-npix",
        # real-5: the laboratory shift tables with a CMH test, each a family of its own.
        "Out14-6-05": "custom:csr-lab-shift-cmh",
        "Out14-6-06": "custom:csr-hylaw-shift-cmh"}
    # A family is a table family of the catalog the kit names, or custom:<slug>.
    catalog = catalogs.load(root / "standard" / kit.standard[0])
    families = {unit for unit, record in catalog.units.items() if record.kind == "table_family"}
    assert {one.family for one in variants.values() if not one.family.startswith("custom:")
            } == families
    # The stage T task of the pilot is a cut for the adverse event summary; a cut that
    # takes one layout of the vital signs is refused.
    assert [d.output for d in kits.cut(kit, [pilot.OUTPUT])] == [pilot.OUTPUT]
    with pytest.raises(kits.KitError, match="leaves Out14-3-3-1b"):
        kits.cut(kit, ["Out14-3-3-1a"])
    # Every design feature of the catalog is stated, and no other; the values are those
    # `PILOT_FEATURES` held in code until read-1b (main ba9e1bb, score/pilot.py), and the two
    # features catalog@4 adds, both false (one parallel group per arm; catalog-4d, 4d2).
    assert kit.features == {**dict.fromkeys((
        "design.always", "design.collects_adverse_events", "design.collects_vital_signs",
        "design.fixed_visits", "design.has_bds_parameters", "design.has_efficacy_set",
        "design.has_exposure", "design.multiple_arms", "design.randomized",
        "design.unscheduled_visits"), True),
        "design.crossover": False, "design.ascending_dose_cohorts": False}
    assert pilot.feature_problems(catalog, kit.features) == []
    assert pilot.features(root) == kit.features == dict(pilot.PILOT_FEATURES)
    # No module of src/ reads `PILOT_FEATURES`: each caller reads the kit of its own root,
    # `features(root)` (ADR-033 decision 3; std-3's loop read it until the merge of main).
    source = root / "src" / "specfirst"
    readers = sorted(path.relative_to(source).as_posix() for path in source.rglob("*.py")
                     if path.relative_to(source).as_posix() != "score/pilot.py"
                     and "PILOT_FEATURES" in path.read_text(encoding="utf-8"))
    assert readers == []
    # Planted: a feature no catalog has (design.crossover was one until catalog@4).
    assert pilot.feature_problems(catalog, {**kit.features, "design.adaptive": False}) == [
        "design.adaptive is no design feature of " + f"{catalog.name}@{catalog.version}"]
    assert "the design feature design.randomized is not stated" in pilot.feature_problems(
        catalog, {k: v for k, v in kit.features.items() if k != "design.randomized"})


def test_the_cut_command_prints_the_outputs_or_refuses(root):
    said: list[str] = []
    assert kits.run_cut(root, "cdiscpilot01", ["Out14-3-3-1b", "Out14-3-3-1a"], said.append) == 0
    assert said == [
        "kit cdiscpilot01: Out14-3-3-1a = tfl-vitals-by-visit[component=horizontal]",
        "kit cdiscpilot01: Out14-3-3-1b = tfl-vitals-by-visit[component=vertical]",
        "kit cdiscpilot01: the cut takes 2 of 35 outputs, every component of each table it "
        "takes"]
    said.clear()
    assert kits.run_cut(root, "cdiscpilot01", ["Out14-3-3-1a"], said.append) == 1
    assert said[0].startswith("kit cdiscpilot01: cut refused: tfl-vitals-by-visit is one "
                              "table in 2 components")
    said.clear()
    assert kits.run_cut(root, "cdiscpilot01", [], said.append) == 1
    assert said == ["kit cdiscpilot01: cut refused: name the outputs the cut takes "
                    "(--outputs ID...)"]


def test_a_csr_reference_over_pages_or_with_a_reading():
    """real-4 (ADR-044, decisions 2 and 3): a table over pages, a reading of its pages."""
    files = [*manifest()["files"], {"path": "gold/reference/csr/CSR.pdf", "source": "p7",
                                    "from": "a/CSR.pdf", "sha256": SHA}]

    def made(**reference) -> dict:
        entry = {"id": "eff", "ars": "gold/events/eff.json", "outputs": [
            {"id": "Out1", "layout": "gold/layout/Out1.yaml",
             "reference": {"csr": "gold/reference/csr/CSR.pdf", "table": "14-5.01",
                           **reference}}]}
        return manifest(files=files, results=[entry])

    def read(**reference) -> kits.CsrTable:
        return kits.parse_kit(made(**reference)).results[0].displays[0].reference

    over = read(pages=[63, 78], reading={"words": [2, 2, 2]})
    assert (over.page, over.last, over.reading) == (63, 78, (("words", (2, 2, 2)),))
    assert over.reading_dict() == {"words": [2, 2, 2]}
    one = read(page=79, reading={"stub": 0, "footnotes": 1})
    assert (one.page, one.last, one.reading_dict()) == (79, None, {"footnotes": 1, "stub": 0})
    assert read(page=79) == kits.CsrTable("gold/reference/csr/CSR.pdf", 79, "14-5.01")
    assert read(page=79).reading_dict() is None
    empty = read(page=79, reading={})  # one page, the wide reader without a reading
    assert (empty.reading, empty.reading_dict()) == ((), {})
    hash(over)  # a display stays hashable
    for reference, message in (
        ({"page": 63, "pages": [63, 78]}, "a reference names the 'csr'"),
        ({"pages": [63]}, "'pages' lists the first page and a later last one"),
        ({"pages": [63, 63]}, "'pages' lists the first page and a later last one"),
        ({"pages": [64, 63]}, "'pages' lists the first page and a later last one"),
        ({"pages": [0, 3]}, "'pages' lists the first page and a later last one"),
        ({"pages": "63-78"}, "'pages' lists the first page and a later last one"),
        ({"pages": [63, 78], "reading": {}}, "an empty reading over pages: leave it out"),
        ({"page": 79, "reading": {"rows": 1}}, "the reading has no option 'rows'"),
        ({"page": 79, "reading": {"stub": -1}}, "'stub' is a number of labels"),
        ({"page": 79, "reading": [1]}, "a reading is a mapping"),
    ):
        with pytest.raises(kits.KitError, match=message):
            kits.parse_kit(made(**reference))


def _notes(root, event_set: str) -> dict[str, list[str]]:
    """The footnotes of each output of an event of the pilot, in their order."""
    event = json.loads((root / f"kits/cdiscpilot01/gold/events/{event_set}.json").read_text(
        encoding="ascii"))
    texts = {part["id"]: part["text"] for section in event["globalDisplaySections"]
             for part in section["subSections"]}
    return {output["id"]: [texts[item["subSectionId"]]
                           for section in output["displays"][0]["display"]["displaySections"]
                           if section["sectionType"] == "Footnote"
                           for item in section["orderedSubSections"]]
            for output in event["outputs"]}


def test_the_lab_shift_tables_share_one_note(root):
    """The owner's one exception for a text no document states (ADR-032) is one text: Table
    14-6.05 prints the note of Table 14-6.04 and Table 14-6.06 its first sentence, and
    nothing else of it (the owner's answer of 2026-12-21)."""
    shared = _notes(root, "csr-real-4d")["Out14-6-04"][0]
    first, rest = re.split(r"(?<=[.])\s+", shared)
    notes = _notes(root, "csr-real-5d")
    assert notes["Out14-6-05"][0] == shared
    assert notes["Out14-6-06"][0] == first
    # The two numbered notes below it are the SAP's, and there is no fourth.
    assert notes["Out14-6-05"][1:] == notes["Out14-6-06"][1:]
    assert all(len(found) == 3 for found in notes.values())
    assert not any(rest in note for note in notes["Out14-6-06"])
