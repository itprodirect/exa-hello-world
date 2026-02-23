"""Entry point for `python -m exa_kit`."""

import click

from exa_kit.cli.search import search
from exa_kit.cli.note import note
from exa_kit.cli.cache_cmd import cache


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
cli.add_command(cache, "cache")

if __name__ == "__main__":
    cli()
