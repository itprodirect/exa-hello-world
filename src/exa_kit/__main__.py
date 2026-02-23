"""Entry point for `python -m exa_kit`."""

import click

from exa_kit.cli.search import search
from exa_kit.cli.note import note


@click.group()
@click.version_option(version="0.1.0", prog_name="exa-kit")
def cli():
    """exa-kit -- Budget-conscious Exa search building blocks.

    Quick start:
        exa-search "your query here"
        exa-note "your topic" --style bullets
    """


cli.add_command(search, "search")
cli.add_command(note, "note")

if __name__ == "__main__":
    cli()
