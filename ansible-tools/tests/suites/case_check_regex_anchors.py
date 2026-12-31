#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests for check_regex_anchors.py (ICASE-01).

Run:  uv run tests/suites/case_check_regex_anchors.py

Why each near-miss exists — every one is a false positive this rule actually produced:
  - a case-SENSITIVE `(?=[A-Z])` in a file that ALSO compiles something with IGNORECASE is the
    CORRECT fix for this trap, so a file-level flag test condemns the fix itself (it did);
  - a fixed 3-line window bled into the NEXT pattern's flags and flagged that same correct branch;
  - prose in a DOCSTRING describing the trap is not an instance of it — the rule's first two
    findings a rule like this produces are its own documentation and the fixtures that test it.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from _paths import CHECKS

SCRIPT = CHECKS / "check_regex_anchors.py"


def run(path: Path) -> tuple[int, str]:
    p = subprocess.run(
        [sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True, timeout=60
    )
    return p.returncode, p.stdout + p.stderr


CASES: list[tuple[str, str, bool, str]] = [
    (
        "bad.py",
        # regex-check: ignore ICASE-01 — this IS the bad pattern, as fixture data for the catch case
        'import re\nP = re.compile(r"(pass|token)(?=[A-Z])", re.IGNORECASE)\n',
        True,
        "[A-Z] lookaround under IGNORECASE",
    ),
    (
        "case_sensitive.py",
        'import re\nC = re.compile(r"(pass)(?=[A-Z])")\n'
        'S = re.compile(r"(pass)[_-]", re.IGNORECASE)\n',
        False,
        "case-SENSITIVE camelCase branch beside an IGNORECASE one (the fix)",
    ),
    (
        "both_cases.py",
        'import re\nB = re.compile(r"[A-Za-z]+(?=[A-Za-z])", re.IGNORECASE)\n',
        False,
        "class already spans both cases",
    ),
    (
        "no_icase.py",
        'import re\nN = re.compile(r"(pass)(?=[A-Z])")\n',
        False,
        "no IGNORECASE anywhere",
    ),
    (
        "docstring.py",
        'import re\n\n\ndef f():\n    """Under IGNORECASE a `(?=[A-Z])` boundary bounds nothing."""\n'
        '    return re.compile(r"x", re.IGNORECASE)\n',
        False,
        "prose in a docstring describing the trap",
    ),
    (
        "no_lookaround.py",
        'import re\nL = re.compile(r"[A-Z]+", re.IGNORECASE)\n',
        False,
        "[A-Z] not doing boundary work",
    ),
    (
        "suppressed.py",
        "import re\n# regex-check: ignore ICASE-01 — intentional, matched case-insensitively on purpose\n"
        'P = re.compile(r"(pass)(?=[A-Z])", re.IGNORECASE)\n',
        False,
        "suppression WITH a reason",
    ),
    (
        "bare_suppress.py",
        "import re\n# regex-check: ignore ICASE-01 —\n"
        'P = re.compile(r"(pass)(?=[A-Z])", re.IGNORECASE)\n',
        True,
        "bare suppression (no reason) does NOT suppress",
    ),
]


def main() -> int:
    failures = []
    with tempfile.TemporaryDirectory(prefix="regex_anchors_test_") as td:
        tmp = Path(td)
        # Exercise paths relative to a disposable consumer, including the worktree rule.
        (tmp / "devkit.toml").write_text('[regex_anchors]\npaths = ["src"]\n')
        os.environ["DEVKIT_ROOT"] = str(tmp)
        for name, content, want, label in CASES:
            p = tmp / name
            p.write_text(content)
            rc, out = run(p)
            fired = "[ICASE-01]" in out
            ok = fired is want and rc == int(want)
            verb = "catch " if want else "exempt"
            print(f"  {'PASS' if ok else 'FAIL'}  ICASE-01 {verb} {label}")
            if not ok:
                failures.append(
                    f"ICASE-01 {'did not fire' if want else 'false-positived'} on {label}:\n{out}"
                )

        # The exclusion is relative to DEVKIT_ROOT. A similar filename still has to fail.
        bad = next(content for _, content, want, _ in CASES if want)
        hidden = tmp / ".claude" / "worktrees" / "sample" / "inside.py"
        hidden.parent.mkdir(parents=True)
        hidden.write_text(bad)
        rc, out = run(hidden)
        if rc != 0 or hidden.name in out:
            failures.append(f"worktree scan failed: {out}")
        near = tmp / "sample_claude_worktrees_lookalike.py"
        near.write_text(bad)
        rc, out = run(near)
        if rc != 1 or near.name not in out or "[ICASE-01]" not in out:
            failures.append(f"worktree lookalike was missed: {out}")

    print(f"\n{len(CASES) + 2 - len(failures)}/{len(CASES) + 2} passed")
    for f in failures:
        print(f"  FAILED: {f}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
