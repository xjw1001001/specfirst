"""The default pair is version 4 (catalog-4d, part 4d2: the switch; ADR-029, ADR-030).

Before the switch two tests allowed what version 4 adds and the default catalog lacked:
tests/unit/test_gen_reaches.py let the row of pop.adsl.subjects stand without an entry, and
tests/unit/test_gen_v3.py set it aside from the rows of the slice. The base session's
condition (2026-12-16): the switch commit restores both to their plain checks, and a test
pins that. Here: the pair is the one those plain checks read, and every row of REACHES and
of REACHES_M1 fits it with nothing set aside.

test_gen_reaches.py is plain again. test_gen_v3.py cannot be: it reads the version-3 pair,
whose slice has no entry pop.adsl.subjects, and REACHES is one table for every version, so
it has that row for version 4. It sets aside what the default catalog adds, computed from
the two catalogs (review of 4d2, P5-1); the plain check of the slice, REACHES equal to its
entries with nothing set aside, is test_gen_v4.py's on version 4.
"""

from __future__ import annotations

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.compile import versions
from specfirst.gen import probes, reaches


def test_the_default_pair_is_version_4(root):
    assert (versions.DEFAULT_CATALOG, versions.DEFAULT_HOUSE) == ("catalog@4", "open-default@4")
    catalog, house = houses.load_pair(root, None, None)
    assert (catalog.label, house.label) == ("catalog@4", "open-default@4")
    assert catalogs.default_dir(root).name == "catalog@4"


def test_every_row_fits_the_default_catalog_with_nothing_set_aside(root):
    catalog = catalogs.load(catalogs.default_dir(root))
    assert reaches.problems(catalog) == []
    assert "pop.adsl.subjects" in catalog.entries and "pop.adsl.subjects" in probes.REACHES
