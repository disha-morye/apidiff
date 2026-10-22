"""CLI entry point for APIDiff."""
from __future__ import annotations

import json

import click

from apidiff.report import report


@click.group()
def main():
    """APIDiff — API compatibility checker between versions."""


@main.command(name="report")
@click.option("--diff", "-d", "diff_file", type=click.Path(exists=True),
              help="Path to a diff JSON file.")
@click.option("--classify", "-c", "classify_file", type=click.Path(exists=True),
              help="Path to a classification JSON file.")
@click.option("--format", "-f", "fmt", type=click.Choice(["table", "json"]),
              default="table", help="Output format.")
def report_cmd(diff_file: str | None, classify_file: str | None, fmt: str):
    """Render a diff + classification as a table or JSON."""
    if not diff_file or not classify_file:
        raise click.UsageError("provide --diff and --classify JSON files")

    diff = _load_json(diff_file)
    classification = _load_json(classify_file)
    result = report(diff, classification)

    if fmt == "json":
        click.echo(json.dumps(result, indent=2))
    else:
        _print_table(result)


def _load_json(path: str) -> dict:
    with open(path) as f:
        return json.load(f)


def _print_table(result: dict) -> None:
    breaking = result["breaking"]
    details = result["details"]
    click.echo(f"Breaking changes: {'YES' if breaking else 'NO'}")
    if details.get("added_fields"):
        click.echo(f"  Added fields: {', '.join(details['added_fields'])}")
    if details.get("removed_fields"):
        click.echo(f"  Removed fields: {', '.join(details['removed_fields'])}")
    if details.get("type_changes"):
        changes = ", ".join(
            f"{c['field']}: {c['old_type']}→{c['new_type']}" for c in details["type_changes"]
        )
        click.echo(f"  Type changes: {changes}")
    if details.get("error_code_shifts"):
        shifts = ", ".join(
            f"{s['old_code']}→{s['new_code']}" for s in details["error_code_shifts"]
        )
        click.echo(f"  Error code shifts: {shifts}")


if __name__ == "__main__":
    main()
