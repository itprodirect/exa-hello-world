# exa-hello-world

A lightweight Python toolkit for searching the web and generating research briefs using the [Exa API](https://exa.ai).

## Quickstart

```bash
# 1. Clone and set up
git clone https://github.com/itprodirect/exa-hello-world.git
cd exa-hello-world
python -m venv .venv && source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -e ".[dev]"

# 2. Configure your API key
cp .env.example .env
# Edit .env and add your Exa API key
# python-dotenv loads .env automatically; or export manually:
#   bash/zsh:    set -a; source .env; set +a
#   PowerShell:  $env:EXA_API_KEY="your_key_here"

# 3. Search the web
exa-search "latest AI research"

# 4. Generate a research brief
exa-note "What is quantum computing?"

# 5. Run tests
python -m pytest tests/ -v --ignore=tests/smoke_test_api.py
```

## Caching (Save Your Credits)

exa-kit automatically caches API responses for 24 hours in `.exa_cache/`. This means:
- Running the same query twice costs credits only once
- Iterating on formatters/UI is free after the first call
- Cache is local and gitignored — never committed

### Cache Commands

```bash
python -m exa_kit cache status    # Check cache size and entries
python -m exa_kit cache clear     # Wipe all cached responses
```

### Bypass Cache

```bash
# Python: pass use_cache=False to any function
from exa_kit import search_highlights
results = search_highlights("query", use_cache=False)
```

## API Reference

### `search_highlights(query, *, num_results=3, use_cache=True, ...)`
Search the web and return highlighted snippets. Returns a dict with `results`, `cost`, and `request_id`.

### `get_contents(urls, *, text_max_chars=3000, use_cache=True)`
Retrieve full text content from up to 3 URLs. Returns a dict with `results` and `cost`.

### `find_similar(url, *, num_results=3, use_cache=True)`
Find pages similar to a given URL. Returns the same shape as `search_highlights`.

### `answer_with_citations(query, *, num_results=5, use_cache=True)`
Generate an AI answer with source citations. Returns a dict with `answer`, `citations`, and `cost`.

## CLI Reference

### `exa-search`

```
exa-search QUERY [-n NUM] [--json]
```

| Option | Description |
|--------|-------------|
| `-n` / `--num` | Number of results (default 3) |
| `--json` | Output raw JSON instead of markdown |

### `exa-note`

```
exa-note QUERY [-s STYLE] [-n SOURCES] [--json]
```

| Option | Description |
|--------|-------------|
| `-s` / `--style` | `executive` (default), `bullets`, or `tweet` |
| `-n` / `--sources` | Number of source results (default 5) |
| `--json` | Output raw JSON instead of markdown |

## Unified CLI

exa-kit also provides a unified command interface:

```bash
python -m exa_kit --version
python -m exa_kit search "query"
python -m exa_kit note "topic" --style executive
python -m exa_kit cache status
```

Or if installed via pip:

```bash
exa-search "query"
exa-note "topic" --style bullets
```

## Cost & Budget

All defaults are set to minimize Exa credit usage (~$10 budget):

| Operation | Est. cost per result | Default results |
|-----------|---------------------|-----------------|
| search | $0.001 | 3 |
| get_contents | $0.003 | 3 (capped) |
| find_similar | $0.001 | 3 |
| answer | $0.005 | 5 |

Session cost is tracked automatically. A warning is printed to stderr when the session total exceeds $0.50. Use `get_session_total()` and `reset_session_total()` to monitor programmatically.

The response cache (`.exa_cache/`) ensures repeated queries during development don't waste credits.
