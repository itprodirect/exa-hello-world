"""CLI command: exa-search — search the web via Exa and print results.

Examples:
    python -m exa_kit.cli.search "latest AI research"
    python -m exa_kit.cli.search "climate change policy" -n 5 --json
"""

import sys

import click

from exa_kit.client import search_highlights, ExaKitError
from exa_kit.formatters import format_search_markdown, format_json, format_cost_footer


@click.command("search")
@click.argument("query")
@click.option("-n", "--num", default=3, type=int, help="Number of results (default 3).")
@click.option("--json", "as_json", is_flag=True, help="Output raw JSON instead of markdown.")
def search(query: str, num: int, as_json: bool):
    """Search the web using Exa and display results."""
    try:
        result = search_highlights(query, num_results=num)
    except ExaKitError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    if as_json:
        click.echo(format_json(result))
    else:
        click.echo(format_search_markdown(result))
        click.echo(format_cost_footer(result["cost"]))


if __name__ == "__main__":
    search()
