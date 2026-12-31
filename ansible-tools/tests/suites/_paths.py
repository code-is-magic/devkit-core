# SPDX-License-Identifier: GPL-3.0-or-later
"""Locate package files and the example consumer configuration for standalone suites."""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHECKS = ROOT / "src" / "ansible_devkit" / "checks"
DISCLOSE = ROOT / "src" / "ansible_devkit" / "disclose" / "disclose.py"
FIXTURE_REPO = Path(__file__).resolve().parent / "fixture_repo"


def use_fixture_config() -> None:
    os.environ.setdefault("DEVKIT_ROOT", str(FIXTURE_REPO))
