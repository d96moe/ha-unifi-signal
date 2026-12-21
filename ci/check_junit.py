#!/usr/bin/env python3
"""Fail unless a junit file has real results: at least one test, no failures, no skips.

Usage: check_junit.py test-results.xml

A skipped test is a false green, and so is a run with no tests at all.
"""

import sys
import xml.etree.ElementTree as ET

root = ET.parse(sys.argv[1]).getroot()
suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
count = {k: sum(int(s.get(k, 0)) for s in suites) for k in ("tests", "failures", "errors", "skipped")}
print("junit: {tests} tests, {failures} failures, {errors} errors, {skipped} skipped".format(**count))
if count["tests"] == 0 or count["failures"] or count["errors"] or count["skipped"]:
    sys.exit("not green: zero tests, failures/errors, or skipped tests")
