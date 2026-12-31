# SPDX-License-Identifier: GPL-3.0-or-later
"""End-to-end behaviour of the commands that template-core invokes."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from ansible_devkit import __version__

ROOT = Path(__file__).resolve().parents[1]


def devkit(*args: str, cwd: Path = ROOT, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "ansible_devkit.cli", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )


def test_version() -> None:
    p = devkit("--version")
    assert p.returncode == 0 and __version__ in p.stdout


def test_check_list_names_every_gate() -> None:
    p = devkit("check", "--list")
    assert p.returncode == 0
    for name in ("silent-guards", "molecule-verify", "lab-triggers", "workflow-fork-guard"):
        assert name in p.stdout
    assert "gate" in p.stdout


def test_unknown_check_is_a_usage_error() -> None:
    p = devkit("check", "no-such-check")
    assert p.returncode == 2
    assert "no check named" in p.stderr


def test_single_check_passes_its_exit_code_through(tmp_path: Path) -> None:
    # A repo with no devkit.toml: silent-guards has a REQUIRED key, so it exits 2, and so must we.
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    p = devkit("check", "silent-guards", cwd=tmp_path)
    assert p.returncode == 2, p.stderr
    assert "silent_guards.vendored_collections_dir" in p.stderr


def test_single_check_findings_exit_1(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "devkit.toml").write_text(
        '[silent_guards]\nvendored_collections_dir = "collections"\n'
    )
    play = tmp_path / "playbooks" / "x.yml"
    play.parent.mkdir()
    play.write_text(
        "---\n- hosts: all\n  tasks:\n    - name: Count\n      ansible.builtin.set_fact:\n"
        "        n: >-\n          {{ s.split('\\n') | length }}\n"
    )
    p = devkit("check", "silent-guards", "playbooks", cwd=tmp_path)
    assert p.returncode == 1, p.stdout + p.stderr
    assert "YAMLESC-01" in p.stdout


def test_argspec_is_a_subcommand() -> None:
    p = devkit("argspec", "--help")
    assert p.returncode == 0 and "generate-all" in p.stdout


def test_disclose_is_a_subcommand() -> None:
    p = devkit("disclose", "--help")
    assert p.returncode == 0 and "--local" in p.stdout and "--since" in p.stdout
