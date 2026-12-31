# SPDX-License-Identifier: GPL-3.0-or-later
"""Dispatch the named checks and generators called by template-core."""

from __future__ import annotations

import subprocess
import sys

import click

from ansible_devkit import __version__
from ansible_devkit.argspec.cli import cli as argspec_cli
from ansible_devkit.checks import BY_NAME, CHECKS
from ansible_devkit.disclose import disclose as scanner


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option(__version__, prog_name="devkit")
def devkit() -> None:
    """Checks and generators for Ansible projects."""


@devkit.command(context_settings={"ignore_unknown_options": True, "allow_extra_args": True})
@click.argument("name", required=False)
@click.argument("args", nargs=-1, type=click.UNPROCESSED)
@click.option("--list", "list_", is_flag=True, help="List the available checks.")
def check(name: str | None, args: tuple[str, ...], list_: bool) -> None:
    """Run a single named check in the caller's environment."""
    if list_:
        if name or args:
            raise click.UsageError("--list does not run a check")
        for item in CHECKS:
            click.echo(f"  {item.name:<24}  gate  {item.summary}")
        return
    if not name:
        raise click.UsageError("name a check or use --list")
    item = BY_NAME.get(name)
    if item is None:
        raise click.UsageError(f"no check named {name!r}. See devkit check --list")
    status = subprocess.run([sys.executable, str(item.path), *args], check=False)
    raise click.exceptions.Exit(status.returncode)


@devkit.command(context_settings={"ignore_unknown_options": True, "help_option_names": []})
@click.argument("args", nargs=-1, type=click.UNPROCESSED)
def disclose(args: tuple[str, ...]) -> None:
    """Check the specified commit and history for disclosure."""
    raise click.exceptions.Exit(scanner.main(list(args)))


devkit.add_command(argspec_cli, "argspec")


def main() -> None:
    devkit()


if __name__ == "__main__":
    main()
