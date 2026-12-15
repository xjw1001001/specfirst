"""The errors of the generator that a caller can act on (base's follow-up of gen-f8).

`KitError` is `kits.KitError`: a kit that cannot be written. `PlantLimit` is a KitError
raised where a plant cannot fit the records of its probe into the data of a design, so a
caller that catches KitError skips such a kit; it stays a RuntimeError, as the plants
raised before. docs/state/gen.md, "Known limits of the plants", lists the limits and how
often a seed meets them.
"""


class KitError(RuntimeError):
    """The kit cannot be written: it fails a property, or its inputs are unusable."""


class PlantLimit(KitError):
    """A plant cannot fit the records of its probe into the data of this design: a limit of
    the plant, with its reason."""
