# This project's own make targets (seeded by template-core; yours to change). Document each with
# `## ` so `make help` lists it. Keep recipes to single tool or script invocations (logic goes in
# tools/ or a stack's code). The root Makefile includes this file on the host and in the
# devcontainer, before the bridge:
# - most targets go inside the `ifeq` below: on the host, the bridge re-runs them in the devcontainer;
# - a target that must run on the host (it needs your git or gh credentials, or Docker as you) goes
#   outside it, listed in HOST_TARGETS.

# Host-only: it pushes a tag as you and asks gh about CI, so it never runs in the devcontainer.
# The host has uv but no venv (the container's lives in a volume), and its uv may predate
# [tool.uv].required-version, which only the container's tooling needs: so dk runs from this
# checkout in a throwaway env (--isolated --with-editable python; stdlib-only, nothing to resolve)
# with the project config skipped (--no-config). Not `tools/dev.py dk`: that runs the dev image's
# pinned dk, and a release must use this checkout's.
HOST_TARGETS += release
.PHONY: release
release: ## host: tag a green main VERSION and push the tag: VERSION=vX.Y.Z [ARGS=--dry-run]
	$(if $(VERSION),,$(error VERSION is required, e.g. make release VERSION=v0.4.0))
	@uv run --no-config --no-project --isolated --with-editable python dk release tag $(VERSION) $(ARGS)

ifeq ($(IN_DEVCONTAINER),1)
# .PHONY: seed
# seed: ## load example data
# 	uv --directory python run python -m mypackage.seed
endif

ifeq ($(IN_DEVCONTAINER),1)
# Keep the checkers out of the shared dk environment. Use a per-container tools venv.
ANSIBLE_TOOLS_UV := UV_LINK_MODE=copy UV_PROJECT_ENVIRONMENT=/tmp/devkit-ansible-tools uv --directory ansible-tools
.PHONY: ansible-tools-lock ansible-tools-test
ansible-tools-lock: ## refresh the Ansible tools lock after changing dependencies
	$(ANSIBLE_TOOLS_UV) lock

ansible-tools-test: ## test the isolated Ansible and runner checks (ARGS selects tests)
	$(ANSIBLE_TOOLS_UV) run --locked --no-editable python -m pytest -n 2 $(ARGS)

python-check: ansible-tools-test
test: ansible-tools-test
endif
