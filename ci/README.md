# CI

| File | What it does |
|---|---|
| `../Jenkinsfile` | On push (SCM poll) and weekly: hassfest + `run_tests.sh`. |
| `Jenkinsfile.sync` | Weekly: snapshot a new core release onto `upstream`, merge into `main`, release when green. |
| `fetch_upstream.py <ver>` | Writes core's pristine `custom_components/unifi` (PyPI wheel, sha256-checked) and `tests/components/unifi` (git tag) + `UPSTREAM_VERSION`. Run on `upstream` only. |
| `add_signal_strings.py` | Adds the fork's strings to `strings.json` and `translations/{en,sv}.json`. Idempotent; keeps each file's formatting. |
| `set_version.py <ver>` | Sets `manifest.json` `version` (one-line text edit) and `hacs.json` `homeassistant` (= `UPSTREAM_VERSION`). |
| `run_tests.sh` | Runs `container_tests.sh` in Docker `python:3.14-slim`, then `check_junit.py`: no junit file, zero tests, failures or any skip = red. |
| `container_tests.sh` | In the container: installs `pytest-homeassistant==UPSTREAM_VERSION` and the integration's requirements (`integration_requirements.py`), constrained by core's `package_constraints.txt` for that release; copies `custom_components/unifi` over the bundled `homeassistant/components/unifi`; runs `tests/`. |

## Why the tests run the fork as `homeassistant.components.unifi`

Core's UniFi tests import and patch `homeassistant.components.unifi`. Copying the fork
over the bundled integration lets the full core suite run unchanged against the fork's
code, which is the code Home Assistant runs when the custom integration overrides core.
`tests/conftest.py` disables custom integration loading for the same reason.

## Merge conflicts

Core regenerates `strings.json`, `translations/*.json` and edits `manifest.json` in most
releases, so merges into `main` often conflict there. The sync job takes core's version of
those files and re-applies the fork's additions with the two scripts above. A conflict in
any other file stops the job without pushing anything: resolve it by hand on `main`, push,
and the next sync run releases.

## Release gate

Nothing is pushed, tagged or released unless hassfest and the whole test suite (core's
tests + `test_fork_signal_sensor.py`) pass on the merged code.
