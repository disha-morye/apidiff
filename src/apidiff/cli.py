"""CLI entry point for APIDiff."""

import click

from apidiff.diff import diff_responses


@click.command()
def main():
    """Run APIDiff on a request specification."""
    click.echo("APIDiff not implemented yet")


@click.group()
def cli():
    """APIDiff — API compatibility checker between versions."""
    pass

cli.add_command(main)
