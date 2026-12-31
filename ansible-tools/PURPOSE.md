---
name: ansible-tools
purpose: Standalone Python package for the runner, Ansible and disclosure checks used by template-core.
owner: project
committed: true
contents: [src/, tests/, pyproject.toml, uv.lock, README.md, LICENSE]
---

# Ansible tools

This package shares the Devkit release commit. Its interpreter and dependencies are separate
from the standard-library-only `dk` command. See [README.md](README.md) for the interface.
