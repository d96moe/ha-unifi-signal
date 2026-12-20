#!/usr/bin/env python3
"""Replace the tree's pristine Home Assistant core UniFi snapshot with a given release.

Usage: fetch_upstream.py <ha-version> [repo-root]

- custom_components/unifi/  <- homeassistant/components/unifi from the PyPI wheel of that
  release (the wheel carries the generated translations/*.json that a custom integration
  needs; the git tree only has strings.json). The wheel's sha256 is checked against PyPI.
- tests/components/unifi/   <- tests/components/unifi from the core git tag.
- UPSTREAM_VERSION          <- the release.

Only run this on the `upstream` branch: it writes the pristine core files, and the fork's
patch is brought in by merging `upstream` into `main`.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

PYPI = "https://pypi.org/pypi/homeassistant/{version}/json"
CORE_GIT = "https://github.com/home-assistant/core.git"
WHEEL_PREFIX = "homeassistant/components/unifi/"
TESTS_PATH = "tests/components/unifi"


def _get(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=300) as resp:  # noqa: S310 (fixed https URLs)
        return resp.read()


def fetch_component(version: str, dest: Path, work: Path) -> None:
    meta = json.loads(_get(PYPI.format(version=version)))
    wheels = [u for u in meta["urls"] if u["packagetype"] == "bdist_wheel"]
    if len(wheels) != 1:
        sys.exit(f"expected exactly one wheel for homeassistant {version}, got {len(wheels)}")
    wheel = wheels[0]
    data = _get(wheel["url"])
    if hashlib.sha256(data).hexdigest() != wheel["digests"]["sha256"]:
        sys.exit("wheel sha256 does not match PyPI")
    whl = work / wheel["filename"]
    whl.write_bytes(data)

    if dest.exists():
        shutil.rmtree(dest)
    with zipfile.ZipFile(whl) as zf:
        members = [m for m in zf.namelist() if m.startswith(WHEEL_PREFIX) and not m.endswith("/")]
        if not members:
            sys.exit("the wheel has no homeassistant/components/unifi")
        for name in members:
            target = dest / name[len(WHEEL_PREFIX):]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(zf.read(name))


def fetch_tests(version: str, dest: Path, work: Path) -> None:
    clone = work / "core"
    subprocess.run(
        # autocrlf off: keep core's LF bytes even when this runs on Windows.
        ["git", "-c", "core.autocrlf=false", "clone", "-q", "--filter=blob:none", "--no-checkout", "--depth", "1",
         "--branch", version, CORE_GIT, str(clone)],
        check=True,
    )
    subprocess.run(["git", "-C", str(clone), "sparse-checkout", "set", "--no-cone", TESTS_PATH], check=True)
    subprocess.run(["git", "-C", str(clone), "checkout", "-q", version], check=True)
    src = clone / TESTS_PATH
    if not src.is_dir():
        sys.exit(f"core {version} has no {TESTS_PATH}")
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)


def main() -> None:
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    version = sys.argv[1]
    root = Path(sys.argv[2] if len(sys.argv) == 3 else ".").resolve()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        fetch_component(version, root / "custom_components" / "unifi", work)
        fetch_tests(version, root / TESTS_PATH, work)
    (root / "UPSTREAM_VERSION").write_text(version + "\n")
    print(f"upstream snapshot = Home Assistant core {version}")


if __name__ == "__main__":
    main()
