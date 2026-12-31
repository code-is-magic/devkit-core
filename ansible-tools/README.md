# Ansible and runner checks

This directory contains the commands used by template-core. It retains the
`ansible_devkit` import, `devkit` command and `argspec` command so a template
update can change the installation source without changing the caller's rules.

| ID | Command | Behaviour |
| --- | --- | --- |
| C1 | `devkit check --list` | List the thirteen named checks with their purpose. |
| C2 | `devkit check NAME [ARGS]` | Run one check in the caller's directory. The exit status is 0 for clean, 1 for findings and 2 for a usage or setup error. |
| C3 | `devkit disclose --help` | Inspect the scanner's arguments. The trusted job must use the scanner, pins and exemptions from main. |
| C4 | `devkit argspec --help` or `argspec --help` | Generate role argument specifications from the project's definitions. |

The checks read the project's `devkit.toml`. The template selects each check by name.
This package does not supply the old project generator, hook installer, aggregate gate
or deployment commands. A caller of those interfaces must stay on its previous release
until migrated.

## Development

Run `make ansible-tools-test` from the repository root. To run one test, use
`make ansible-tools-test ARGS="tests/test_cli.py"`. After changing the tool dependencies
run `make ansible-tools-lock` and review the lock diff. Use the Devkit release's full
commit and `#subdirectory=ansible-tools` for the tool source. The normal dk installation
continues to use `#subdirectory=python`.

## Origin

The checks, scanner and fixtures are adapted from
[ansible-devkit v0.8.0](https://github.com/Richard-Lynch/ansible-devkit/tree/419c69aba5c932d3ff96ea1f979964bcb120cfae).
This subdirectory retains the original [GPL-3.0-or-later licence](LICENSE).
