#!/usr/bin/env bash
# Run Home Assistant core's own UniFi tests, plus this fork's, against the fork's code.
#
# Usage: ci/run_tests.sh            (from anywhere in the repo; needs docker)
#
# Runs ci/container_tests.sh in python:3.14-slim (see there), then refuses a green result
# without real test results: no junit file, zero tests or any skipped test is a failure.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"
VERSION=$(tr -d '[:space:]' < UPSTREAM_VERSION)
[ -n "$VERSION" ] || { echo "UPSTREAM_VERSION is empty" >&2; exit 1; }
echo "=== tests against Home Assistant $VERSION ==="

rm -f test-results.xml
# The container script is a separate file on purpose: inline in a single-quoted bash -c
# string, an apostrophe in a comment ended the string early and pytest never ran while
# the job still went green (build #4, 2026-12-21).
docker run --rm -v "$ROOT":/src -w /src --user "$(id -u):$(id -g)" -e HOME=/tmp \
    -e VERSION="$VERSION" python:3.14-slim bash ci/container_tests.sh

[ -s test-results.xml ] || { echo "no test-results.xml: pytest did not run" >&2; exit 1; }
python3 ci/check_junit.py test-results.xml
