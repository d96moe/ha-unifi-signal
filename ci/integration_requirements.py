#!/usr/bin/env python3
"""Print the pip requirements of the fork's integration and of its HA dependencies.

Reads custom_components/unifi/manifest.json plus the bundled manifests of its
dependencies/after_dependencies (e.g. unifi_discovery) from the installed homeassistant.
"""

import json
import pathlib

import homeassistant

components = pathlib.Path(homeassistant.__file__).parent / "components"
fork = json.loads(pathlib.Path("custom_components/unifi/manifest.json").read_text())
reqs = list(fork.get("requirements", []))
for dep in fork.get("dependencies", []) + fork.get("after_dependencies", []):
    manifest = components / dep / "manifest.json"
    if manifest.exists():
        reqs += json.loads(manifest.read_text()).get("requirements", [])
print("\n".join(reqs))
