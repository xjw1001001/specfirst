"""The limits of the plants (base's follow-up of gen-f8, item 1): where a plant cannot fit
its records into the data of a design, it raises `errors.PlantLimit`, a KitError that keeps
the plant's reason, so a caller that catches KitError skips the kit; the kit leaves no
folder. The seeds are those of gen-f8's sweep (`kit_seed("f8-sweep", n)`) that meet each
limit within seconds, without R; docs/state/gen.md, "Known limits of the plants"."""

from __future__ import annotations

import pytest

from specfirst.gen import kits

LIMITS = (
    (17, r"no weight up to [0-9.]+ kg and height give a body mass index in"),
    (159, r"probe statistic_at_rounding_half: no column of the demographics table"),
    (100, r"probe category_with_zero_count: no term can be shown with a column of zero"),
)


@pytest.mark.parametrize(("number", "reason"), LIMITS, ids=["bmi", "rounding-half", "zero"])
def test_a_limit_of_a_plant_is_a_kit_error_with_its_reason(root, tmp_path, number, reason):
    out = tmp_path / "kit"
    with pytest.raises(kits.KitError, match=reason) as caught:
        kits.generate(root, kits.kit_seed("f8-sweep", number), out, kits.split_of(number),
                      with_r=False, number=number, scope="m1")
    from specfirst.gen import errors

    assert isinstance(caught.value, errors.PlantLimit)
    assert not out.exists()


def test_the_error_of_a_kit_is_one_class():
    from specfirst.gen import errors

    assert kits.KitError is errors.KitError
    assert issubclass(errors.PlantLimit, kits.KitError)
    assert issubclass(errors.PlantLimit, RuntimeError)
