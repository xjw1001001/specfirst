"""import-1 (ADR-052): the readers of `specfirst kit import` on public files of the fetch
cache. Nothing of them is written into the checkout, and no test prints a sentence of them.

- P1-pilot: the SDTM and the SAP of the CDISC pilot, imported. The tables are those of the
  kit cdiscpilot01; the drafted arms are those its documents state (Pbo 0, Xan_Lo 54, Xan_Hi
  81 mg), and the model is open.
- P2-lzzt: each Dataset-JSON file of LZZT against the transport file beside it. The only
  differences are those named here.
- P3-sas: public sas7bdat files; a cut one is refused.
- P4-text: four public documents: every paragraph has its anchor, the same bytes twice, and
  the number of headings found and missed.

These tests carry the marker `evidence` and are run by the gate import-1.
"""

from __future__ import annotations

import math
import shutil

import pyarrow.parquet as pq
import pytest
import yaml

from specfirst.importing import draft, folder, tables, text
from specfirst.paths import cache_dir

pytestmark = pytest.mark.evidence

PILOT, LZZT = "phuse/data/sdtm/cdiscpilot01", "c360i/data/source/LZZT/sdtm"
SAP = "p7/cdiscpilot01/spec/source/SAP.pdf"
KIT_SDTM = "p7/cdiscpilot01/data/sdtm"  # what kits/cdiscpilot01/kit.yaml pins (its `files`)
# dataset -> variable -> how many values differ, and how many by more than the last bits (a
# number written as decimal text). TS: an apostrophe that the transport file holds as the
# byte 0x92 of another encoding.
DIFFER = {"cm": {"CMDOSE": (92, 0)},
          "lb": {"LBSTRESN": (9310, 0), "LBSTNRLO": (3942, 0), "LBSTNRHI": (10720, 0),
                 "VISITNUM": (250, 0)},
          "qs": {"QSSTRESN": (22, 3)}, "ts": {"TSVAL": (3, 3)}}
SAS = {"FDA/dm": (162, 27), "FDA/ex": (159, 20), "FDA/ds": (636, 15),
       "Accenture/dm": (633, 26), "Accenture/ex": (19090, 23), "Accenture/ds": (2631, 15)}
# document -> pages, headings, entries of its table of contents that stand nowhere, signs
# written as <U+XXXX>
TEXTS = {SAP: (51, 56, 2, 0),
         "c360i/data/protocol/LZZT/Lzzt_protocol_redacted.pdf": (97, 63, 0, 19),
         "c360i/data/protocol/NCT01797120/protocol/NCT01797120.pdf": (115, 81, 9, 13),
         "c360i/data/protocol/NCT01797120/sap/SAP_NCT01797120.pdf": (36, 42, 1, 0)}


@pytest.fixture(scope="module")
def cache(root):
    return cache_dir(root)


@pytest.fixture(scope="module")
def pilot(root, cache, tmp_path_factory):
    """The pilot as a person's folder, imported: (kit folder, the lines on the screen)."""
    base = tmp_path_factory.mktemp("pilot")
    source = base / "study"
    (source / "sdtm").mkdir(parents=True)
    for path in sorted((cache / PILOT).iterdir()):
        if path.suffix in (".xpt", ".xml", ".pdf"):
            shutil.copyfile(path, source / "sdtm" / path.name)
    shutil.copyfile(cache / SAP, source / "SAP.pdf")
    said: list[str] = []
    assert folder.run(root, source, base / "pilot", {}, said.append) == 0, said
    return base / "pilot", said


def differences(one, two) -> dict[str, tuple[int, int]]:
    """Variable -> values that differ, and by more than the last bits; no value is shown."""
    assert one.column_names == two.column_names and one.num_rows == two.num_rows
    found = {}
    for name in one.column_names:
        pairs = [(a, b) for a, b in zip(one.column(name).to_pylist(),
                                        two.column(name).to_pylist(), strict=True) if a != b]
        far = sum(not (isinstance(a, float) and isinstance(b, float)
                       and math.isclose(a, b, rel_tol=1e-12)) for a, b in pairs)
        if pairs:
            found[name] = (len(pairs), far)
    return found


def test_p1_the_tables_of_the_pilot_are_those_of_its_kit(root, cache, pilot):
    kit, _ = pilot
    pinned = {item["path"] for item in yaml.safe_load(
        (root / "kits/cdiscpilot01/kit.yaml").read_text(encoding="ascii"))["files"]
        if item["path"].startswith("inputs/data/sdtm/") and item["path"].endswith(".parquet")}
    assert len(pinned) > 5
    for path in sorted(pinned):
        name = path.rpartition("/")[2]
        assert differences(pq.read_table(kit / path), pq.read_table(cache / KIT_SDTM / name)) \
            == {}, name
    print(f"P1-pilot: {len(pinned)} datasets equal to those of kits/cdiscpilot01")


def test_p1_the_drafted_arms_are_those_the_pilot_states(pilot):
    kit, said = pilot
    drafted = yaml.safe_load((kit / draft.FILE).read_text(encoding="ascii"))
    items = {item["id"]: item for item in drafted["items"]}
    assert [(a["code"], a["dose"], a["unit"]) for a in items["design.arms"]["value"]] == [
        ("Pbo", 0.0, "mg"), ("Xan_Lo", 54.0, "mg"), ("Xan_Hi", 81.0, "mg")]
    assert items["design.model"]["value"] is None and items["design.model"]["open"]
    assert not [line for line in said if "Xanomeline" in line]
    print("P1-pilot: Pbo 0, Xan_Lo 54, Xan_Hi 81 mg; open: "
          + "; ".join(f"{name} ({', '.join(kinds)})" for name, kinds in draft.kinds(drafted)))


def test_p2_dataset_json_and_transport_files_of_lzzt_agree(cache):
    found, files = {}, sorted((cache / LZZT).glob("*.json"))
    for path in files:
        other = tables.read(path.with_suffix(".xpt")).data
        read = tables.read(path).data
        assert read.schema.types == other.schema.types, path.name
        found[path.stem] = differences(read, other)
    assert len(files) == 22
    assert {name: value for name, value in found.items() if value} == DIFFER
    print(f"P2-lzzt: {len(files)} datasets, {len(files) - len(DIFFER)} equal in every value")


@pytest.mark.parametrize("name", sorted(SAS))
def test_p3_public_sas7bdat_files(cache, name):
    path = cache / "phuse/tested/SAS/DS/data" / f"{name}.sas7bdat"
    read = tables.read(path)
    assert (read.data.num_rows, read.data.num_columns) == SAS[name]
    assert read.reader == "sas7bdat" and tables.domain_of(path.stem, read.data) == path.stem
    assert "double" in map(str, read.data.schema.types)
    print(f"P3-sas: {name}: {SAS[name][0]} rows, {SAS[name][1]} variables")


def test_p3_a_cut_sas7bdat_file_is_refused(cache, tmp_path):
    whole = (cache / "phuse/tested/SAS/DS/data/FDA/ex.sas7bdat").read_bytes()
    for size in (len(whole) - 1, len(whole) - 32768, len(whole) // 2, 3000, 100):
        (tmp_path / "ex.sas7bdat").write_bytes(whole[:size])
        with pytest.raises(tables.Refused):
            tables.read(tmp_path / "ex.sas7bdat")


@pytest.mark.parametrize("name", sorted(TEXTS), ids=lambda n: n.rpartition("/")[2])
def test_p4_public_documents(cache, name):
    found = text.read(cache / name)
    assert text.read(cache / name) == found
    assert text.anchor_problems(found.text) == []
    assert found.text.isascii() and not found.empty_pages
    assert (found.pages, found.headings, len(found.not_found), found.unknown) == TEXTS[name]
    print(f"P4-text: {name.rpartition('/')[2]}: {found.pages} pages, {found.paragraphs} "
          f"paragraphs, {found.headings} headings, {len(found.not_found)} not found")
