# exa-hello-world

A lightweight Python toolkit for searching the web and generating research briefs using the [Exa API](https://exa.ai).

## Quickstart

```bash
# 1. Clone and set up
git clone https://github.com/itprodirect/exa-hello-world.git
cd exa-hello-world
python -m venv .venv && source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt

# 2. Configure your API key
cp .env.example .env
# Edit .env and add your Exa API key

# 3. Search the web
PYTHONPATH=src python -m exa_kit.cli.search "latest AI research"

# 4. Generate a research brief
PYTHONPATH=src python -m exa_kit.cli.note "What is quantum computing?"

# 5. Run tests
PYTHONPATH=src python -m pytest tests/ -v --ignore=tests/smoke_test_api.py
```

## API Reference

### `search_highlights(query, *, num_results=3, ...)`
Search the web and return highlighted snippets. Returns a dict with `results`, `cost`, and `request_id`.

### `get_contents(urls, *, text_max_chars=3000)`
Retrieve full text content from up to 3 URLs. Returns a dict with `results` and `cost`.

### `find_similar(url, *, num_results=3)`
Find pages similar to a given URL. Returns the same shape as `search_highlights`.

### `answer_with_citations(query, *, num_results=5)`
Generate an AI answer with source citations. Returns a dict with `answer`, `citations`, and `cost`.

## CLI Reference

### `exa-search`

```
python -m exa_kit.cli.search QUERY [-n NUM] [--json]
```

| Option | Description |
|--------|-------------|
| `-n` / `--num` | Number of results (default 3) |
| `--json` | Output raw JSON instead of markdown |

### `exa-note`

```
python -m exa_kit.cli.note QUERY [-s STYLE] [-n SOURCES] [--json]
```

| Option | Description |
|--------|-------------|
| `-s` / `--style` | `executive` (default), `bullets`, or `tweet` |
| `-n` / `--sources` | Number of source results (default 5) |
| `--json` | Output raw JSON instead of markdown |

## Cost & Budget

All defaults are set to minimize Exa credit usage (~$10 budget):

| Operation | Est. cost per result | Default results |
|-----------|---------------------|-----------------|
| search | $0.001 | 3 |
| get_contents | $0.003 | 3 (capped) |
| find_similar | $0.001 | 3 |
| answer | $0.005 | 5 |

Session cost is tracked automatically. A warning is printed to stderr when the session total exceeds $0.50. Use `get_session_total()` and `reset_session_total()` to monitor programmatically.
