"""CLI command: cache management for exa-kit."""

import click

from exa_kit.cache import cache_clear, cache_status


@click.group("cache")
def cache():
    """Manage the exa-kit response cache."""


@cache.command("status")
def status():
    """Show cache size, entries, and age range."""
    info = cache_status()
    if info["entries"] == 0:
        click.echo("Cache is empty.")
        return
    kb = info["total_bytes"] / 1024
    click.echo(f"Entries:  {info['entries']}")
    click.echo(f"Size:     {kb:.1f} KB")
    click.echo(f"Oldest:   {info['oldest']}")
    click.echo(f"Newest:   {info['newest']}")


@cache.command("clear")
def clear():
    """Delete all cached responses."""
    count = cache_clear()
    click.echo(f"Cleared {count} cached entries.")
