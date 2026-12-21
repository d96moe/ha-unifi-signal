#!/usr/bin/env python3
"""Set the fork's release version in manifest.json and the minimum HA version in hacs.json.

Usage: set_version.py <fork-version> [repo-root]

The fork version is "<core version>.<n>" (e.g. 2026.12.2.1): the core release the code is
taken from plus a fork counter. hacs.json's "homeassistant" is set to that core release,
so Marketplace only offers an update once HA itself runs at least that version: the code
is that release's integration and may use helpers older HA versions lack.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO_URL = "https://github.com/d96moe/ha-unifi-signal"


def main() -> None:
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    version = sys.argv[1]
    root = Path(sys.argv[2] if len(sys.argv) == 3 else ".")
    core = (root / "UPSTREAM_VERSION").read_text().strip()
    if not version.startswith(core + "."):
        sys.exit(f"fork version {version} must be {core}.<n>")

    # Text edit, not a json rewrite: keep core's formatting so merges of new core
    # releases only ever touch the one "version" line. Core's manifest has no version;
    # it sorts last (hassfest: domain, name, then alphabetical).
    manifest_path = root / "custom_components" / "unifi" / "manifest.json"
    text = manifest_path.read_text(encoding="utf-8")
    # hassfest rules for custom integrations: documentation must point at the custom
    # integration's own docs, and a requirement HA itself depends on must be a minimum
    # (">=") so it can follow HA's own updates of that package.
    text = re.sub(r'"documentation": "[^"]*"', f'"documentation": "{REPO_URL}"', text)
    if '"issue_tracker"' not in text:
        text = re.sub(r'(\n  "integration_type": [^\n]*\n)', rf'\1  "issue_tracker": "{REPO_URL}/issues",\n', text, count=1)
    text = re.sub(r'"(aiounifi)==([^"]+)"', r'"\1>=\2"', text)
    lines = [ln for ln in text.rstrip("\n").split("\n") if not ln.lstrip().startswith('"version":')]
    if lines[-1].strip() != "}":
        sys.exit("manifest.json: unexpected layout (last line is not '}')")
    lines[-2] = lines[-2].rstrip().rstrip(",") + ","
    lines.insert(-1, f'  "version": "{version}"')
    manifest_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    json.loads(manifest_path.read_text(encoding="utf-8"))  # still valid json

    hacs_path = root / "hacs.json"
    hacs = json.loads(hacs_path.read_text(encoding="utf-8"))
    hacs["homeassistant"] = core
    hacs_path.write_text(json.dumps(hacs, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"version {version} (Home Assistant >= {core})")


if __name__ == "__main__":
    main()
