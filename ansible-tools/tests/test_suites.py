# SPDX-License-Identifier: GPL-3.0-or-later
"""Execute every standalone checker suite, one per test, and reject missing results."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SUITES = sorted((ROOT / "tests" / "suites").glob("case_*.py"))


def test_there_are_suites() -> None:
    from ansible_devkit.checks import CHECKS

    required = {"case_" + c.script for c in CHECKS if c.name != "inventory-strict"}
    required.update({"case_disclose.py", "case_models.py"})
    assert required <= {p.name for p in SUITES}


@pytest.mark.parametrize("suite", SUITES, ids=[p.name for p in SUITES])
def test_suite(suite: Path) -> None:
    env = {k: v for k, v in os.environ.items() if k != "DEVKIT_ROOT"}
    proc = subprocess.run(
        [sys.executable, str(suite)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=900,
    )
    report = proc.stdout + proc.stderr
    assert proc.returncode == 0, f"{suite.name} exited {proc.returncode}\n{report[-6000:]}"
    # A suite that prints nothing has not run its cases; "0/0 passed" is not a pass. The suites
    # report in a few styles: per-case PASS/ok lines with an "N/M passed" total, unittest's
    # "Ran N tests ... OK", "ALL PASS" / "all passed", or "0 failure(s)" after PASS lines.
    total = re.search(r"(\d+)/(\d+) passed", report)
    ran = re.search(r"Ran (\d+) tests?", report)
    if total:
        assert total.group(1) == total.group(2) != "0", report[-2000:]
    elif ran:
        assert int(ran.group(1)) > 0 and "\nOK" in report, report[-2000:]
    else:
        positive = ("ALL PASS", "all passed", "0 failure(s)")
        assert any(m in report for m in positive), report[-2000:]
        assert re.search(r"^  (?:PASS|ok) ", report, re.M), report[-2000:]
