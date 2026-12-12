"""Masked keys (ADR-047, decision 8): a reproduction kit of a release with no licence
shows a subject in its report by rank, never by its identifier."""

from __future__ import annotations

import pyarrow as pa
import pytest

from specfirst import kit, reproduce


def tables():
    reference = pa.table({"USUBJID": ["P201-0002", "P201-0001"], "AGE": [40.0, 31.0]})
    built = pa.table({"USUBJID": ["P201-0001", "P201-0002", "P201-0003"],
                      "AGE": [31.0, 41.0, 50.0]})
    return reference, built


def unexplained(mask):
    reference, built = tables()
    token = reproduce.MASK.set(mask)
    try:
        diff = reproduce.compare("ADSL", reference, built)
        return reproduce.explain({"ADSL": diff}, []).unexplained
    finally:
        reproduce.MASK.reset(token)


def test_masks_rank_every_value_of_the_columns_on_both_sides():
    reference, built = tables()
    assert reproduce.masks(("USUBJID",), reference, built) == {
        "P201-0001": "S1", "P201-0002": "S2", "P201-0003": "S3"}
    assert reproduce.masks(("SUBJID",), reference, built) == {}


def test_a_mask_is_the_rank_among_both_sides_not_the_place_in_the_reference():
    # ADR-047, decision 8 (its wording corrected in phmpt-1): S<n> is the rank of the
    # identifier among the values of both sides, sorted. The reference's order (S1 for
    # P201-0005) and its sorted order (S1 for P201-0003) give other numbers: a mask by
    # either fails here.
    reference = pa.table({"USUBJID": ["P201-0005", "P201-0003"]})
    built = pa.table({"USUBJID": ["P201-0004", "P201-0001", None]})
    found = reproduce.masks(("USUBJID",), reference, built)
    assert found == {"P201-0001": "S1", "P201-0003": "S2", "P201-0004": "S3",
                     "P201-0005": "S4"}
    assert found == reproduce.masks(("USUBJID",), built, reference)  # either side first


def test_a_masked_report_names_no_subject():
    reference, built = tables()
    lines = unexplained(reproduce.masks(("USUBJID",), reference, built))
    text = "\n".join(lines)
    assert "P201-" not in text
    assert "('S3',)" in text and "('S2',)" in text  # the row only ours has; the cell
    # Planted: without the mask the same lines name the subjects.
    plain = "\n".join(unexplained(None))
    assert "P201-0003" in plain and "P201-0002" in plain


def test_a_key_twice_is_named_masked():
    table = pa.table({"USUBJID": ["P201-0001", "P201-0001"]})
    token = reproduce.MASK.set({"P201-0001": "S1"})
    try:
        with pytest.raises(reproduce.ReproduceError) as error:
            reproduce.rows_of(table, ("USUBJID",))
    finally:
        reproduce.MASK.reset(token)
    assert "S1" in str(error.value) and "P201" not in str(error.value)


def manifest(**build):
    base = {"sdtm": "inputs/data/sdtm", "reference": "gold/reference/adam",
            "compile": {"datasets": ["ADSL"]}, "decisions": "gold/decisions/d.jsonl"}
    return {"kit": 0, "id": "demo-kit", "title": "Demo", "tier": "D",
            "pins": {"engines": {"yamaa": "0.7.0"}, "sources": {"demo": "a" * 40}},
            "build": {**base, **build},
            "standard": {"catalog": "catalog@3", "house": "open-default@3"},
            "files": [{"path": "inputs/data/sdtm/dm.xpt", "source": "demo",
                       "from": "dm.xpt", "sha256": "b" * 64},
                      {"path": "gold/reference/adam/adsl.xpt", "source": "demo",
                       "from": "adsl.xpt", "sha256": "c" * 64}]}


def test_a_kit_names_the_columns_it_masks():
    assert kit.parse_kit(manifest(mask=["USUBJID"])).mask == ("USUBJID",)
    assert kit.parse_kit(manifest()).mask == ()


def test_a_kit_may_name_the_keys_of_a_dataset():
    made = kit.parse_kit(manifest(keys={"ADSL": ["USUBJID", "_RECORD"]}))
    assert made.keys_of("ADSL") == ("USUBJID", "_RECORD") and made.keys_of("ADVS") is None
    assert kit.parse_kit(manifest()).keys_of("ADSL") is None


@pytest.mark.parametrize("keys", [["USUBJID"], {"ADVS": ["USUBJID"]}, {"ADSL": []},
                                  {"ADSL": "USUBJID"}, {"ADSL": ["USUBJID", "USUBJID"]},
                                  {"ADSL": ["usubjid"]}])
def test_bad_keys_are_refused(keys):
    with pytest.raises(kit.KitError, match="build.keys"):
        kit.parse_kit(manifest(keys=keys))


@pytest.mark.parametrize("mask", ["USUBJID", ["usubjid"], ["USUBJID", "USUBJID"], [1]])
def test_a_bad_mask_is_refused(mask):
    with pytest.raises(kit.KitError, match="build.mask"):
        kit.parse_kit(manifest(mask=mask))
