# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks used by template-core. Each runs in its own process in the consumer's directory."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Check:
    name: str
    script: str
    summary: str

    @property
    def path(self) -> Path:
        return Path(__file__).with_name(self.script)


CHECKS: tuple[Check, ...] = (
    Check(
        "inventory-strict",
        "check_inventory_strict.py",
        "inventory plugin expressions require strict evaluation (INVSTRICT-01)",
    ),
    Check(
        "silent-guards",
        "check_silent_guards.py",
        "guards, gates and conditionals in Ansible YAML that cannot fire or test the wrong thing",
    ),
    Check(
        "rootfs-seal",
        "check_rootfs_seal.py",
        "an immutable rootfs unsealed outside a block whose always: re-seals it",
    ),
    Check(
        "vendored-secrets",
        "check_vendored_secrets.py",
        "credential-shaped keys in files vendored under roles/*/files/",
    ),
    Check(
        "agent-tree-writes",
        "check_agent_tree_writes.py",
        "a root-run write by name under a tree an unprivileged agent can write (AGENTTREE-01)",
    ),
    Check(
        "molecule-verify",
        "check_molecule_verify.py",
        "a molecule scenario whose verify.yml can never run (MOLVERIFY-01..06)",
    ),
    Check(
        "no-tracked-ignored",
        "check_no_tracked_ignored.py",
        "a tracked path that .gitignore lists, or a tracked symlink that is absolute or self-resolving",
    ),
    Check(
        "defaults-resolved",
        "check_defaults_resolved.py",
        "a generated <name>__default that nothing in the role reads (RESOLVE-02)",
    ),
    Check(
        "regex-anchors",
        "check_regex_anchors.py",
        "Python regexes that look anchored and are not (ICASE-01)",
    ),
    Check(
        "dependencies",
        "check_dependencies.py",
        "dependencies pinned the standard's way: no ad-hoc installs, images and actions pinned, "
        "collection dependencies declared as ranges (DEP-02..05, baseline-FAIL)",
    ),
    Check(
        "diff-leak",
        "check_diff_leak.py",
        "a task rendering a credential into a file without no_log (--diff prints it; DIFFLEAK-01)",
    ),
    Check(
        "workflow-fork-guard",
        "check_workflow_fork_guard.py",
        "a job a fork PR can trigger that may select a self-hosted runner (FORKGUARD-01)",
    ),
    Check(
        "lab-triggers",
        "check_lab_triggers.py",
        "a job that can reach a privileged self-hosted runner outside a push-to-main-only "
        "workflow (LABTRIGGER-01)",
    ),
)

BY_NAME = {check.name: check for check in CHECKS}
