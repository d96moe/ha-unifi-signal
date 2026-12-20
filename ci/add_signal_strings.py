#!/usr/bin/env python3
"""Add the fork's signal-strength strings to strings.json and translations/{en,sv}.json.

Usage: add_signal_strings.py [repo-root]

Idempotent. Core's translation files change with nearly every release, so a merge of a new
core version often conflicts on them. The sync job then takes core's version of these files
and runs this script, instead of failing on a conflict that is only about our added keys.
The original formatting is kept: indent per file, \\u escapes in the generated translations,
and the trailing newline (or its absence).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

LABELS = {
    "en": ("Signal strength", "Signal strength sensors for wireless clients",
           "Create signal strength (dBm) sensors for wireless clients."),
    "sv": ("Signalstyrka", "Signalstyrkesensorer för trådlösa klienter",
           "Skapa signalstyrkesensorer (dBm) för trådlösa klienter."),
}


def _add_option(node: object, data: str, desc: str) -> int:
    """Add the option next to allow_uptime_sensors in every section that has it."""
    found = 0
    if isinstance(node, dict):
        if "allow_uptime_sensors" in node.get("data", {}):
            node["data"]["allow_signal_sensors"] = data
            node.setdefault("data_description", {})["allow_signal_sensors"] = desc
            found += 1
        for value in node.values():
            found += _add_option(value, data, desc)
    return found


def patch(path: Path, lang: str, indent: int, ascii_only: bool) -> None:
    raw = path.read_text(encoding="utf-8")
    doc = json.loads(raw)
    name, data, desc = LABELS[lang]
    doc["entity"]["sensor"]["client_signal_strength"] = {"name": name}
    if not _add_option(doc, data, desc):
        sys.exit(f"{path}: no section with allow_uptime_sensors (core layout changed?)")
    out = json.dumps(doc, indent=indent, ensure_ascii=ascii_only)
    if raw.endswith("\n"):
        out += "\n"
    path.write_text(out, encoding="utf-8", newline="\n")


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".") / "custom_components" / "unifi"
    patch(root / "strings.json", "en", 2, ascii_only=False)
    patch(root / "translations" / "en.json", "en", 4, ascii_only=True)
    patch(root / "translations" / "sv.json", "sv", 4, ascii_only=True)
    print("signal strings added")


if __name__ == "__main__":
    main()
