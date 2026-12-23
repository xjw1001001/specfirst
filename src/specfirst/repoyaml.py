"""The repository's own YAML, read by PyYAML's C reader (BACKLOG i54.versions-read-once).

The files every compile reads again and again (standard/versions.yaml, the method registry,
the catalog and the houses) are read by libyaml, about eight times faster than by PyYAML's
Python reader and to the same data (tests/unit/test_versions_read_once.py).

Only for files of the repository. On a text nested very deep (200,000 brackets) libyaml's
reader ends the process, where the Python reader raises: a module that reads text from outside
(a model's answer, a person's fragment, a kit from elsewhere) keeps `yaml.safe_load`. Both
raise `yaml.YAMLError` for a text that is no YAML; the words of the error differ.
"""

from __future__ import annotations

from typing import IO

import yaml

# PyYAML may be built without libyaml: then the Python reader, the same data more slowly.
_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def load(source: str | IO[str]) -> object:
    """What `yaml.safe_load` gives for a file of the repository."""
    return yaml.load(source, Loader=_LOADER)
