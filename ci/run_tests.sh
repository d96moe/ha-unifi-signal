#!/usr/bin/env bash
# Run Home Assistant core's own UniFi tests, plus this fork's, against the fork's code.
#
# Usage: ci/run_tests.sh            (from anywhere in the repo; needs docker)
#
# In a python:3.14-slim container: install pytest-homeassistant==UPSTREAM_VERSION (core's
# published test harness, pins homeassistant==UPSTREAM_VERSION), the integration's own
# requirements, then copy custom_components/unifi over the bundled
# homeassistant/components/unifi and run tests/. Core's tests import and patch
# homeassistant.components.unifi, so the fork is tested under that name, the same code HA
# runs when the custom integration overrides the core one.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"
VERSION=$(tr -d '[:space:]' < UPSTREAM_VERSION)
[ -n "$VERSION" ] || { echo "UPSTREAM_VERSION is empty" >&2; exit 1; }
echo "=== tests against Home Assistant $VERSION ==="

rm -f test-results.xml
docker run --rm -v "$ROOT":/src -w /src --user "$(id -u):$(id -g)" -e HOME=/tmp \
    -e VERSION="$VERSION" python:3.14-slim bash -ec '
    python -m venv /tmp/venv
    . /tmp/venv/bin/activate
    pip install -q --upgrade pip
    # Pinned by core's constraints for that release: the harness does not pin HA's optional
    # deps (habluetooth 10.0.0, 2026-12-20, broke every test setup unpinned).
    pip install -q -c "https://raw.githubusercontent.com/home-assistant/core/$VERSION/homeassistant/package_constraints.txt" \
        "pytest-homeassistant==$VERSION"
    # Requirements of the integration and of its dependencies (unifi_discovery).
    python - > /tmp/reqs.txt <<EOF
import json, pathlib, homeassistant
comp = pathlib.Path(homeassistant.__file__).parent / "components"
fork = json.loads(pathlib.Path("custom_components/unifi/manifest.json").read_text())
reqs = list(fork.get("requirements", []))
for dep in fork.get("dependencies", []) + fork.get("after_dependencies", []):
    manifest = comp / dep / "manifest.json"
    if manifest.exists():
        reqs += json.loads(manifest.read_text()).get("requirements", [])
print("\n".join(reqs))
EOF
    if [ -s /tmp/reqs.txt ]; then pip install -q -c "https://raw.githubusercontent.com/home-assistant/core/$VERSION/homeassistant/package_constraints.txt" -r /tmp/reqs.txt; fi
    SITE=$(python -c "import homeassistant, pathlib; print(pathlib.Path(homeassistant.__file__).parent)")
    rm -rf "$SITE/components/unifi"
    cp -r custom_components/unifi "$SITE/components/unifi"
    python -m pytest tests -p no:cacheprovider -q --tb=short --junitxml=test-results.xml
'
