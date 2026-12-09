# Environment

Linux with Python and R side by side (PLAN.md section 2.4). The reference
platform is Ubuntu 24.04 on x86_64, also under WSL2. Rule R3: everything is
pinned.

| File | What it pins | Written by |
| --- | --- | --- |
| `apt-packages.txt` | the system packages: Python 3.12, poppler, git, compilers | hand |
| `r-version.txt` | the exact R version, installed from CRAN's repository for Ubuntu | hand |
| `system.lock` | versions of the system packages. R and its recommended packages (`r-*`) are pins: `system.sh` installs them, `specfirst doctor` fails on a difference. The rest is information | `lock.sh` |
| `requirements.in` | the top-level Python requirements | hand |
| `requirements.lock` | every Python package: exact version and hashes | `lock.sh` (uv) |
| `r-packages.txt` | the R packages the project loads | hand |
| `r-repo.txt` | the dated CRAN snapshot they come from | hand |
| `r-packages.lock` | every R package in the project library: exact version | `lock.sh` |
| `core-source.txt` | CDISC CORE: repository, release tag and commit of its source | hand |
| `core-requirements.in` | the Python requirements of CORE, from its `pyproject.toml` | hand |
| `core-requirements.lock` | every Python package of CORE's own environment: exact version and hashes | `lock.sh` (uv) |
| `core-sdist.txt` | packages of that lock without a wheel, built from their pinned source archive | hand |
| `engine-files.txt` | files of an engine that come from elsewhere: today the yamaa wheel, by URL and SHA-256 | hand |
| `engines.json` | the engine manifest: every file above that fixes an engine, and the method registry, each with version, SHA-256, source and license | `specfirst engines manifest --write` |

R's base and recommended packages (Matrix, MASS, mgcv and the like) come
with the pinned R. Everything else is in the project library, and the R
scripts load from those two places only, never from a personal library.

## Install

```bash
sudo bash env/system.sh    # once per machine
make install               # env/install.sh: virtual environment and R library, then specfirst doctor
```

`install.sh` installs exactly what the locks list: Python wheels with
`--require-hashes`, R packages from the dated snapshot, and it stops when
the result differs from a lock. `specfirst doctor` repeats that comparison
at any time.

CDISC CORE, the conformance checker of generated SDTM, is installed last
(`python -m specfirst.cdisccore install`, docs/decisions/ADR-006.md): a
virtual environment of its own from `core-requirements.lock` and its source
at the commit of `core-source.txt`, with the rules it ships. CORE runs from
that source; nothing of it is in the project's Python environment.

## Where things go

`scripts/env.sh` decides. By default everything is inside the checkout:
`.venv`, `.r-lib`, `.core` and `third_party/cache`, all ignored by git. With
`SPECFIRST_HOME` set, or when the checkout is on a Windows drive under WSL,
they go to `$SPECFIRST_HOME` (default `~/.local/share/specfirst`): one
virtual environment per checkout, one R library and one fetch cache shared
by all checkouts and worktrees. CORE goes to `core/<commit>-<lock>` there:
one install per pair of pins, shared by every checkout that has those pins.

## Changing the environment

Edit `requirements.in`, `r-packages.txt` or `r-repo.txt`, run `make lock`
on the reference platform, run `make install` and the gate, and commit the
new locks with the change that needs them.

For another R version, or newer builds of R's recommended packages: edit
`r-version.txt`, run `sudo SPECFIRST_RELOCK=1 bash env/system.sh`, then
`make lock` as above. Without `SPECFIRST_RELOCK=1`, `system.sh` installs
exactly the `r-cran-*` versions of `system.lock`.

For another release of CORE: edit `core-source.txt` and, when CORE's
`pyproject.toml` changed, `core-requirements.in`; then `make lock`,
`make install` and `specfirst gate gen-1a`. The findings the gate accepts
(`src/specfirst/gen/core_findings.yaml`) were read for one release.

After any of these, and after a change of `standard/methods/registry.json`:
`specfirst engines manifest --write`, and commit `engines.json` with the change. The entry
that was current moves to `superseded`; nothing is removed (docs/decisions/ADR-036.md).
`specfirst engines manifest --check` fails on a manifest that is not the checkout's; it
runs in the gate repo-1 and before a release, not in the unit tests.

An install never resolves versions by itself: `install_r.R` stops when
`r-packages.lock` is missing, and pip installs with `--require-hashes`.

Without a network in the install environment, pip can take the locked
files from a folder (`PIP_NO_INDEX=1`, `PIP_FIND_LINKS=<folder>`), and
`SPECFIRST_CORE_URL` can name a local clone that holds the pinned commit of
CORE. The hashes and the commit are checked all the same.

## Not here yet

The container definition that PLAN.md section 12 lists under `env/` comes
with the container isolation of M2 (section 11.2).
