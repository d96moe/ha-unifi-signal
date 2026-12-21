#!/usr/bin/env bash
# Runs inside python:3.14-slim from ci/run_tests.sh (repo mounted at /src, VERSION set).
#
# Installs pytest-homeassistant==VERSION (core's published test harness, pins
# homeassistant==VERSION) and the integration's requirements, all constrained by core's
# package_constraints.txt for VERSION: the harness does not pin HA's optional deps, and
# habluetooth 10.0.0 (2026-12-20) broke every test setup when unpinned. Then copies
# custom_components/unifi over the bundled homeassistant/components/unifi and runs tests/.
# Core's tests import and patch homeassistant.components.unifi, so the fork is tested under
# that name: the same code HA runs when the custom integration overrides the core one.
set -euo pipefail

: "${VERSION:?VERSION not set}"
CONSTRAINTS="https://raw.githubusercontent.com/home-assistant/core/${VERSION}/homeassistant/package_constraints.txt"

python -m venv /tmp/venv
# shellcheck disable=SC1091
. /tmp/venv/bin/activate
pip install -q --upgrade pip
pip install -q -c "$CONSTRAINTS" "pytest-homeassistant==${VERSION}"

# Requirements of the integration and of its dependencies (unifi_discovery).
python ci/integration_requirements.py > /tmp/reqs.txt
if [ -s /tmp/reqs.txt ]; then
    pip install -q -c "$CONSTRAINTS" -r /tmp/reqs.txt
fi

SITE=$(python -c "import homeassistant, pathlib; print(pathlib.Path(homeassistant.__file__).parent)")
rm -rf "${SITE}/components/unifi"
cp -r custom_components/unifi "${SITE}/components/unifi"
python -m pytest tests -p no:cacheprovider -q --tb=short --junitxml=test-results.xml
