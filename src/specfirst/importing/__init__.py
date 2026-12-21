"""A study's own folder as a kit (`specfirst kit import`; import-1, issue #69, ADR-052).

    tables    the readers of the SDTM: XPT, sas7bdat, Dataset-JSON
    text      a document as anchored ASCII text
    draft     the draft design, from DM, EX and the trial design datasets
    folder    the import: a folder read, checked and written as a kit
    build     an imported kit built from a file of decision records

This file holds what the rest of the package asks of a kit folder: whether it was
imported, and what may be done with it. An imported study may be confidential: nothing
here, and no message of the package, shows a value of the data or a sentence of a document.
"""

from __future__ import annotations

from pathlib import Path

KEY = "imported"  # the key of kit.yaml
TIER = "E"
SPLIT = "imported"
FORMAT = 1
FLAG = "--allow-imported"
FLAG_HELP = ("make a reader's task of an imported kit: the reader sends the documents of the "
             "study to the provider of its model (ADR-052)")


def manifest_of(kit_dir: Path | str) -> dict | None:
    """The kit.yaml of a folder that is an imported kit, else None."""
    import yaml

    path = Path(kit_dir) / "kit.yaml"
    if not path.is_file():
        return None
    try:
        held = yaml.safe_load(path.read_text(encoding="ascii"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return None
    return held if is_imported(held) else None


def is_imported(manifest: object) -> bool:
    """Any one of the three marks is enough: a kit that lost one is still not to be read."""
    return isinstance(manifest, dict) and (
        KEY in manifest or manifest.get("tier") == TIER or manifest.get("split") == SPLIT)


def no_gold(kit_dir: Path | str, done: str = "scored against it") -> str | None:
    """Why a command that needs gold refuses this folder, or None when it is not imported."""
    if manifest_of(kit_dir) is None:
        return None
    return (f"{Path(kit_dir).name} is an imported kit: it has no gold, so nothing can be "
            f"{done} (ADR-052)")


def guard(kit_dir: Path | str, manifest: object, allowed: bool) -> str | None:
    """Why no reader's task is made of this kit, or None. The one guard of ADR-052: every
    task of every reader is written by `harness.task.build`, which asks here."""
    if allowed or not is_imported(manifest):
        return None
    return (f"{Path(kit_dir).name} is an imported kit. A reader sends its documents to the "
            f"provider of the model. If you may do that, add {FLAG} (ADR-052)")


def refused_run(given: dict) -> str | None:
    """Why `specfirst run <what>` does not start on the kit its arguments name, or None: the
    check of the command line, before anything is written or a reader is looked for.
    `harness.task.build` and `harness.runs` hold the same rules for every other caller."""
    kits, what = given.get("kits"), given.get("what")
    for folder in sorted(Path(kits).iterdir()) if kits and Path(kits).is_dir() else []:
        if manifest_of(folder) is not None:
            return no_gold(folder)
    kit = given.get("kit")
    manifest = manifest_of(kit) if kit else None
    if manifest is None:
        return None
    if what not in ("task", "arm", "api") or given.get("score") or given.get("arm") == "C":
        return no_gold(kit)
    if given.get("keep"):
        return (f"{Path(kit).name} is an imported kit: a run on it is never kept, since the "
                "kept runs are files of the repository (ADR-052)")
    return guard(kit, manifest, bool(given.get("allow_imported"))) or refused_change(kit)


def changed(kit_dir: Path | str) -> list[str]:
    """The files of a kit folder that are not those its kit.yaml lists, each with why."""
    from specfirst.gen import kits as genkits

    folder = Path(kit_dir)
    listed, held = genkits.read_manifest(folder).get("files") or {}, genkits.all_files(folder)
    return sorted([f"{path}: missing" for path in set(listed) - set(held)]
                  + [f"{path}: not listed" for path in set(held) - set(listed)]
                  + [f"{path}: changed" for path in set(listed) & set(held)
                     if listed[path] != held[path]])


def refused_change(kit_dir: Path | str) -> str | None:
    """One line that names the files of a changed kit, or None."""
    found = changed(kit_dir)
    if not found:
        return None
    more = f" and {len(found) - 3} more" if len(found) > 3 else ""
    return (f"{Path(kit_dir).name} is not the kit that was imported: {'; '.join(found[:3])}"
            f"{more}. Import the study again")


def around(path: Path | str) -> Path | None:
    """The imported kit a path lies in, or None."""
    here = Path(path).resolve()
    return next((folder for folder in (here, *here.parents)
                 if manifest_of(folder) is not None), None)
