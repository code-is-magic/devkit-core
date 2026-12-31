"""Both packages travel on a single release without sharing a runtime."""

import tomllib
from pathlib import Path

from devkit_core.classify import RULES, load_rules, matches


def test_release_covers_each_distribution_and_keeps_dk_standalone() -> None:
    root = Path(__file__).resolve().parents[2]
    rules = load_rules(root / RULES)
    for name in ("python", "ansible-tools"):
        package = root / name
        project = package / "pyproject.toml"
        for path in (project, *(package / "src").rglob("*.py")):
            rel = path.relative_to(root).as_posix()
            assert matches(rel, rules["shipped"]), rel
            assert not matches(rel, rules["template_owned"]), rel
        assert not matches(f"{name}/tests/test_example.py", rules["shipped"])
    dk = tomllib.loads((root / "python/pyproject.toml").read_text())
    assert dk["project"]["dependencies"] == []
