# SPDX-License-Identifier: GPL-3.0-or-later
"""Only safe diagnostics may leave the scanner, including via its JSON outputs."""

import json
import os
import secrets
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.fixture
def consumer(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "devkit.toml").write_text('[dependencies]\nrequirement_files = ["requirements.txt"]\n')
    subprocess.run(["git", "add", "devkit.toml"], cwd=tmp_path, check=True)
    subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
         "commit", "-qm", "test project"],
        cwd=tmp_path, check=True,
    )
    return tmp_path


def invoke(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "ansible_devkit.cli", *args],
        cwd=repo, capture_output=True, text=True, check=False, timeout=30,
        env={**os.environ, "DEVKIT_ROOT": str(repo)},
    )


@pytest.mark.parametrize("bad_yaml", ["private: [{}", "- {}", "private: [null, {}]"])
def test_bad_private_input_stops_without_reproducing_it(consumer: Path, bad_yaml: str) -> None:
    marker = secrets.token_hex(18)
    (consumer / "cache.json").write_text(json.dumps({"test": secrets.token_hex(18)}))
    (consumer / "declared.yml").write_text(bad_yaml.format(marker))
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=consumer, text=True).strip()
    result = invoke(
        consumer, "disclose", "--repo", str(consumer), "--sha", head,
        "--secrets-cache", "cache.json", "--secrets-declared", "declared.yml",
        "--report", "result.json",
    )
    assert result.returncode == 2
    report = (consumer / "result.json").read_text()
    assert marker not in result.stdout + result.stderr + report
    assert "declared secrets" in report


def test_install_source_does_not_reach_baselines_or_messages(consumer: Path) -> None:
    marker = secrets.token_hex(18)
    url = f"https://example.invalid/package?value={marker}"
    path = consumer / ".github/workflows/build.yml"
    path.parent.mkdir(parents=True)
    path.write_text(
        "on: push\njobs:\n  build:\n    runs-on: ubuntu-latest\n    steps:\n"
        f"      - run: pip install {url}\n      - run: pip install -e {url}\n"
        f"      - run: pip install -r {url}\n"
    )
    subprocess.run(["git", "add", "."], cwd=consumer, check=True)
    scan = invoke(consumer, "check", "dependencies")
    assert scan.returncode == 1
    assert "DEP-02" in scan.stdout
    assert marker not in scan.stdout + scan.stderr
    save = invoke(consumer, "check", "dependencies", "--update-baseline")
    assert save.returncode == 0
    baseline = (consumer / "deps-baseline.json").read_text()
    assert marker not in save.stdout + save.stderr + baseline
    assert sum(json.loads(baseline)["entries"].values()) == 3


def test_existing_parse_finding_and_reason_remain_paired(consumer: Path) -> None:
    file = consumer / ".github/workflows/bad.yml"
    file.parent.mkdir(parents=True)
    file.write_text("jobs: [")
    subprocess.run(["git", "add", "."], cwd=consumer, check=True)
    # Build the v0.8.0 key from its original components.
    key = "DEP-04|.github/workflows/bad.yml|" + "unparse" + "able"
    (consumer / "deps-baseline.json").write_text(json.dumps({
        "entries": {key: 1}, "reasons": {key: "existing fixture finding"}
    }))
    result = invoke(consumer, "check", "dependencies")
    assert result.returncode == 0, result.stderr + result.stdout
