"""Panel groups use subject membership even when their definitions overlap."""

import pandas as pd
import pytest

from specfirst.ae.groups import resolve
from specfirst.ae.view import ViewError

SL = pd.DataFrame({"CODE": [1, 2, 3, 4, None]}, index=[20, 9, 4, 6, 3])
LEFT = {"id": "l", "label": "Left", "where": {"column": "CODE", "op": "le", "value": 2}}


def test_forward_references_hidden_members_and_disjoint_batches():
    groups = [
        {"id": "all", "label": "All", "members": ["union", "r"]},
        {"id": "union", "label": "Union", "members": ["l", "middle"]},
        {"id": "middle", "label": "Inner",
         "where": {"column": "CODE", "op": "in", "value": [2, 3]}},
        {"id": "r", "label": "Right", "where": {"column": "CODE", "op": "eq", "value": 4}},
        LEFT,
        {"id": "z", "label": "Unused", "where": {"column": "CODE", "op": "gt", "value": 4}},
    ]
    columns = ["l", "union", "all", "r", "z"]
    labels, batches = resolve(SL, groups, columns)
    assert list(labels) == columns
    assert list(labels.values()) == ["Left", "Union", "All", "Right", "Unused"]
    assert [list(b) for b in batches] == [["l", "r", "z"], ["union"], ["all"]]
    expected = {"l": [20, 9], "union": [20, 9, 4], "all": [20, 9, 4, 6], "r": [6], "z": []}
    for batch in batches:
        for name, selected in batch.items():
            assert selected.index.equals(SL.index)
            assert list(SL.index[selected]) == expected[name]


@pytest.mark.parametrize("columns", [[], "l", [""], ["other"], ["l", "l"], [{}]])
def test_unknown_or_invalid_columns(columns):
    with pytest.raises(ViewError):
        resolve(SL, [LEFT], columns)


@pytest.mark.parametrize("groups", [
    None, [], [LEFT, LEFT], [LEFT, {}], [LEFT, None],
    [LEFT, dict(LEFT, id=" ")], [LEFT, dict(LEFT, id="h", label="")],
    [LEFT, dict(LEFT, id="h", members=["l"])], [LEFT, dict(LEFT, id="h", typo=True)],
    [LEFT, dict(LEFT, id="h", where={"column": "ABSENT", "op": "present"})],
    [LEFT, {"id": "h", "label": "Hidden", "members": ["b"]},
     {"id": "b", "label": "Back", "members": ["h"]}],
])
def test_invalid_groups_even_when_hidden(groups):
    with pytest.raises(ViewError):
        resolve(SL, groups, ["l"])


@pytest.mark.parametrize("members", ["l", [], ["l", "l"], ["h"], ["unknown"], [" "], [[]]])
def test_invalid_members(members):
    with pytest.raises(ViewError):
        resolve(SL, [LEFT, {"id": "h", "label": "Hidden", "members": members}], ["l"])


def test_labels_must_be_unique_among_visible_columns():
    groups = [LEFT, dict(LEFT, id="h")]
    resolve(SL, groups, ["l"])
    with pytest.raises(ViewError):
        resolve(SL, groups, ["l", "h"])
