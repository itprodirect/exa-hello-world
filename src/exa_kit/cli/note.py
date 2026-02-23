"""CLI command: exa-note — generate a research brief with citations via Exa.

Examples:
    python -m exa_kit.cli.note "What is quantum computing?"
    python -m exa_kit.cli.note "Benefits of solar energy" -s bullets --json
"""

import sys

import click

from exa_kit.client import answer_with_citations, ExaKitError
from exa_kit.formatters import format_note_markdown, format_json, format_cost_footer
from exa_kit.validators import validate_style


@click.command("note")
@click.argument("query")
@click.option("-s", "--style", default="executive", type=click.Choice(["executive", "bullets", "tweet"]), help="Output style (default executive).")
@click.option("-n", "--sources", default=5, type=int, help="Number of source results (default 5).")
@click.option("--json", "as_json", is_flag=True, help="Output raw JSON instead of markdown.")
def note(query: str, style: str, sources: int, as_json: bool):
    """Generate a research brief with citations using Exa."""
    try:
        result = answer_with_citations(query, num_results=sources)
    except ExaKitError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    if as_json:
        click.echo(format_json(result))
    else:
        click.echo(format_note_markdown(result, style=style))
        click.echo(format_cost_footer(result["cost"]))


if __name__ == "__main__":
    note()
