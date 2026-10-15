"""CLI entry point for APIDiff."""

import click
from apidiff.cli import main

@click.group()
def cli():
    """APIDiff — API compatibility checker between versions."""
    pass

cli.add_command(main)
