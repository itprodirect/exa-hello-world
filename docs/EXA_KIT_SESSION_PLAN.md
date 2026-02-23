# exa-kit Session Plan

**Date:** 2026-02-22  
**Repo:** `itprodirect/exa-hello-world`  
**Stack:** Python (exa-py already in deps)  
**Goal:** Ship reusable Exa search building blocks + CLI tools tonight

---

## Plan Overview

### What We're Building

A lightweight Python package called **exa-kit** (living inside this repo's existing `src/` structure) that wraps the Exa API with:

1. **Four core functions** — `search_highlights`, `get_contents`, `find_similar`, `answer_with_citations` — each with budget-conscious defaults, input validation, and automatic cost/request-ID logging.
2. **Two CLI commands** — `exa-search` and `exa-note` — for quick terminal demos with markdown-friendly output, `--json` flag, and cost reporting.
3. **Unit tests** for pure logic (formatters, option merging, validation) that cost $0, plus a gated smoke-test script for live API calls.
4. **Project hygiene** — `.env.example`, `.gitignore` audit, README quickstart, and a `SESSION_LOG.md`.

### Why This Architecture

- **Reuse across projects:** The `exa_kit` module has zero coupling to any specific app. Import it from Safe-Link, Claims, Policy-Dispute, etc.
- **Budget protection:** Defaults cap `num_results` at 3–5, use `highlights` mode (cheaper than full `contents`), and every call logs estimated cost.
- **Demo-ready:** CLI commands let you show results in 10 seconds without writing code.

### Key Decision: Python (Not TypeScript)

The repo is 100% Python today (`exa-py` in requirements.txt, `src/exa_hw/` package, Jupyter notebooks). Adding Node/TS would mean a second runtime, `package.json`, `tsconfig.json`, build tooling — unnecessary complexity for tonight. Python + Click gives us the same ergonomic CLIs with zero new runtime dependencies.

---

## Repo Current State (Pre-Implementation)

```
exa-hello-world/
├── .env.example              # empty
├── .gitignore                # Python-focused, already covers .env/
├── README.md                 # empty
├── requirements.txt          # exa-py, openai, jupyter, etc. — 90+ pinned deps
├── notebooks/
│   └── 01_exa_hello_world.ipynb  # empty
└── src/
    └── exa_hw/
        ├── __init__.py       # empty
        ├── exa_client.py     # empty
        └── prompts.py        # empty
```

**Observations:**
- `.gitignore` already covers `.env/`, `__pycache__/`, `.venv/`
- No `.env.local` pattern — we'll add it
- `src/exa_hw/` is the existing package — we'll build `exa_kit` as a **sibling** package under `src/` to keep separation clean
- `requirements.txt` is fully pinned — we'll add `click` only

---

## Proposed File Tree (New/Modified Files)

```
exa-hello-world/
├── .env.example                    # MODIFIED — add EXA_API_KEY placeholder
├── .gitignore                      # MODIFIED — add .env.local
├── README.md                       # MODIFIED — add Quickstart / Demo section
├── SESSION_LOG.md                  # NEW — describes what was built
├── requirements.txt                # MODIFIED — add click
├── notebooks/
│   └── 01_exa_hello_world.ipynb    # (untouched)
├── src/
│   ├── exa_hw/                     # (untouched — existing package)
│   │   ├── __init__.py
│   │   ├── exa_client.py
│   │   └── prompts.py
│   └── exa_kit/                    # NEW — reusable building blocks
│       ├── __init__.py             # public API exports
│       ├── client.py               # core wrapper: 4 main functions
│       ├── config.py               # defaults, budget limits, env loading
│       ├── cost.py                 # cost estimation + logging
│       ├── formatters.py           # output formatters (markdown, json, etc.)
│       ├── validators.py           # input validation helpers
│       └── cli/
│           ├── __init__.py
│           ├── search.py           # `exa-search` command
│           └── note.py             # `exa-note` command
├── tests/
│   ├── __init__.py
│   ├── test_validators.py          # unit tests — $0
│   ├── test_formatters.py          # unit tests — $0
│   ├── test_cost.py                # unit tests — $0
│   ├── test_config.py              # unit tests — $0
│   └── smoke_test_api.py           # manual run only — spends credits
└── demo_checklist.md               # 3 example queries to run
```

**Total new files: 16** | **Modified files: 4**

---

## Step-by-Step Execution Plan

### Step 0: Environment & Hygiene Setup

```bash
# 0a. Update .env.example
echo 'EXA_API_KEY=your_exa_api_key_here' > .env.example

# 0b. Patch .gitignore — add .env.local if not present
echo '' >> .gitignore
echo '# ---- Secrets ----' >> .gitignore
echo '.env.local' >> .gitignore
echo '.env' >> .gitignore

# 0c. Install click (only new dep)
# Add to requirements.txt: click==8.1.8
pip install click python-dotenv exa-py --break-system-packages

# 0d. Create package directories
mkdir -p src/exa_kit/cli tests
touch src/exa_kit/__init__.py src/exa_kit/cli/__init__.py tests/__init__.py
```

### Step 1: Core Module — `src/exa_kit/`

#### 1a. `config.py` — Defaults + Environment Loading

```python
# Key behaviors:
# - Loads EXA_API_KEY from env (dotenv supported)
# - NEVER prints or logs the key
# - Defines DEFAULT_NUM_RESULTS = 3, MAX_NUM_RESULTS = 10
# - Defines DEFAULT_HIGHLIGHTS_CHARS = 200
# - Defines BUDGET_WARN_THRESHOLD = 0.50 (dollars)
```

#### 1b. `validators.py` — Input Validation

```python
# Key behaviors:
# - validate_query(q) → stripped string, min 2 chars, max 1000
# - validate_urls(urls) → list[str], 1–10 valid http(s) URLs
# - validate_num_results(n) → int clamped to 1..MAX_NUM_RESULTS
# - validate_style(s) → one of "executive", "bullets", "tweet"
# - All raise ValueError with human-readable messages
```

#### 1c. `cost.py` — Cost Estimation + Logging

```python
# Key behaviors:
# - estimate_cost(num_results, mode) → float (dollars)
#     Based on Exa pricing: ~$0.001/search, ~$0.003/contents, etc.
#     (We'll use conservative estimates)
# - log_request(method, num_results, cost_est, request_id=None)
#     Prints structured log line: [exa-kit] method=search n=3 est_cost=$0.003 req_id=...
# - Accumulates session total; warn if approaching budget threshold
```

#### 1d. `client.py` — The Four Core Functions

```python
# Each function:
# 1. Validates inputs via validators.py
# 2. Merges user options with config defaults
# 3. Calls exa-py SDK
# 4. Logs cost via cost.py
# 5. Returns structured result dict

def search_highlights(query: str, **options) -> dict:
    """Search Exa, return URLs + titles + highlight snippets.
    Defaults: num_results=3, highlights=True, full_contents=False"""

def get_contents(urls: list[str], **options) -> dict:
    """Fetch full page contents for 1-3 URLs.
    Defaults: max 3 URLs, text only (no images)"""

def find_similar(url: str, **options) -> dict:
    """Find pages similar to the given URL.
    Defaults: num_results=3, highlights=True"""

def answer_with_citations(query: str, **options) -> dict:
    """Get an LLM-generated answer with source citations.
    Defaults: num_results=5 sources, highlights=True"""
```

#### 1e. `formatters.py` — Output Formatting

```python
# Key behaviors:
# - format_search_markdown(results) → markdown string with URLs, titles, snippets
# - format_note_markdown(answer, citations, style) → styled markdown brief
#     style="executive" → 3-5 sentence summary + citation list
#     style="bullets"   → bullet-point key takeaways + citation list
#     style="tweet"     → ≤280 char summary + top 3 links
# - format_json(results) → pretty-printed JSON string
# - format_cost_footer(cost_info) → "💰 Est. cost: $0.003 | Session total: $0.009"
```

#### 1f. `__init__.py` — Public API

```python
from .client import search_highlights, get_contents, find_similar, answer_with_citations
from .config import configure
from .cost import get_session_total, reset_session_total
```

### Step 2: CLI Commands — `src/exa_kit/cli/`

#### 2a. `search.py` — `exa-search` Command

```python
# Usage:
#   exa-search "latest cybersecurity CVEs 2026"
#   exa-search "florida wind insurance" --num 5 --json
#
# Options:
#   <query>          Required positional arg
#   --num, -n        Number of results (default: 3)
#   --json           Output raw JSON instead of markdown
#   --help           Show help text with examples
#
# Output (default):
#   ## Search: "latest cybersecurity CVEs 2026"
#
#   1. **CVE-2026-XXXX Critical Vulnerability** — https://...
#      > Short highlight snippet here...
#
#   2. **Another Result** — https://...
#      > Snippet...
#
#   ---
#   💰 Est. cost: $0.003 | Results: 3
```

#### 2b. `note.py` — `exa-note` Command

```python
# Usage:
#   exa-note "florida property insurance reform 2026" --style executive
#   exa-note "Exa API features" --style bullets --sources 5 --json
#
# Options:
#   <query>              Required positional arg
#   --style, -s          One of: executive, bullets, tweet (default: executive)
#   --sources, -n        Number of sources to cite (default: 5, max: 10)
#   --json               Output raw JSON
#   --help               Show help with examples
#
# Output (executive style):
#   ## Brief: "florida property insurance reform 2026"
#
#   Florida's 2026 property insurance reforms include... (3-5 sentences)
#
#   ### Sources
#   1. [Title](url) — "highlight snippet"
#   2. [Title](url) — "highlight snippet"
#   ...
#
#   ---
#   💰 Est. cost: $0.012 | Sources: 5
```

#### 2c. CLI Entry Points

We'll register CLIs via script entry in a lightweight way — no setup.py needed for now:

```bash
# Run directly:
python -m exa_kit.cli.search "query here"
python -m exa_kit.cli.note "query here" --style bullets

# Or with aliases (add to README):
alias exa-search='python -m exa_kit.cli.search'
alias exa-note='python -m exa_kit.cli.note'
```

### Step 3: Tests

#### 3a. Unit Tests (Free — No API Calls)

| File | Tests |
|------|-------|
| `test_validators.py` | `validate_query` accepts/rejects edge cases, `validate_urls` filters bad URLs, `validate_num_results` clamps correctly, `validate_style` rejects unknown |
| `test_formatters.py` | `format_search_markdown` renders correctly, `format_note_markdown` respects style, `format_cost_footer` formats dollars, `format_json` is valid JSON |
| `test_cost.py` | `estimate_cost` returns expected values, session accumulator works, budget warning triggers at threshold |
| `test_config.py` | Defaults load correctly, env override works (mocked), missing key raises clear error |

```bash
# Run all unit tests:
python -m pytest tests/ -v --ignore=tests/smoke_test_api.py
```

#### 3b. Smoke Test (Manual — Spends ~$0.01)

`tests/smoke_test_api.py`:
```python
"""
Manual smoke test — run only when you want to verify live API connectivity.
Expected cost: ~$0.01

Usage:
    python tests/smoke_test_api.py
"""
# 1. search_highlights("Anthropic Claude") → assert ≥1 result
# 2. find_similar("https://anthropic.com") → assert ≥1 result
# 3. Print session cost total
# Skips answer_with_citations (most expensive)
```

### Step 4: Documentation

#### 4a. README.md — Quickstart Section

```markdown
## Quickstart / Demo

### Setup
1. Clone the repo
2. Copy `.env.example` to `.env` and add your Exa API key
3. Install deps: `pip install -r requirements.txt`

### Quick Search
python -m exa_kit.cli.search "cybersecurity AI tools 2026"

### Generate a Brief
python -m exa_kit.cli.note "florida wind insurance reform" --style executive --sources 5

### Run Tests (Free)
python -m pytest tests/ -v --ignore=tests/smoke_test_api.py

### Smoke Test (Spends ~$0.01)
python tests/smoke_test_api.py
```

#### 4b. SESSION_LOG.md

Documents what was built, architectural decisions, and how to verify.

#### 4c. demo_checklist.md

Three example queries to validate the build:

| # | Command | What to Check |
|---|---------|---------------|
| 1 | `python -m exa_kit.cli.search "Anthropic Claude 2026"` | Returns 3 results, shows titles + highlights + cost |
| 2 | `python -m exa_kit.cli.note "public adjuster software tools" --style bullets --sources 3` | Bullet-point output, 3 citations, cost under $0.02 |
| 3 | `python -m exa_kit.cli.search "exa.ai API" --num 1 --json` | Valid JSON output, single result, cost info in JSON |

---

## Definition of Done Checklist

- [ ] `.env.example` contains `EXA_API_KEY=your_exa_api_key_here`
- [ ] `.gitignore` includes `.env`, `.env.local`
- [ ] `src/exa_kit/` package exists with all 7 module files
- [ ] `src/exa_kit/cli/` has `search.py` and `note.py` with `--help` working
- [ ] All 4 core functions (`search_highlights`, `get_contents`, `find_similar`, `answer_with_citations`) implemented with validation, defaults, and cost logging
- [ ] `python -m pytest tests/ -v --ignore=tests/smoke_test_api.py` → all green, 0 API calls
- [ ] `python -m exa_kit.cli.search --help` prints usage with examples
- [ ] `python -m exa_kit.cli.note --help` prints usage with examples
- [ ] `--json` flag works on both CLIs
- [ ] Cost footer appears on all CLI output
- [ ] API key is NEVER printed or logged anywhere
- [ ] README has Quickstart section with exact commands
- [ ] `SESSION_LOG.md` exists
- [ ] `demo_checklist.md` exists with 3 test queries
- [ ] Smoke test exists but is NOT run by default test command

---

## Commit Plan

### Commit 1: `feat: scaffold exa-kit package with config, validators, cost tracking`

**Files:**
- `.env.example` (modified)
- `.gitignore` (modified)
- `requirements.txt` (modified — add `click`)
- `src/exa_kit/__init__.py`
- `src/exa_kit/config.py`
- `src/exa_kit/validators.py`
- `src/exa_kit/cost.py`
- `tests/__init__.py`
- `tests/test_validators.py`
- `tests/test_cost.py`
- `tests/test_config.py`

**Verify:** `python -m pytest tests/ -v` → all green

### Commit 2: `feat: add core Exa client wrapper + formatters + unit tests`

**Files:**
- `src/exa_kit/client.py`
- `src/exa_kit/formatters.py`
- `tests/test_formatters.py`
- `tests/smoke_test_api.py`

**Verify:** `python -m pytest tests/ -v --ignore=tests/smoke_test_api.py` → all green

### Commit 3: `feat: add exa-search and exa-note CLI commands + docs`

**Files:**
- `src/exa_kit/cli/__init__.py`
- `src/exa_kit/cli/search.py`
- `src/exa_kit/cli/note.py`
- `README.md`
- `SESSION_LOG.md`
- `demo_checklist.md`

**Verify:**
- `python -m exa_kit.cli.search --help` → shows usage
- `python -m exa_kit.cli.note --help` → shows usage
- Full demo checklist (if API key available)

---

## Claude Code Implementation Prompt

Copy and paste the following prompt into Claude Code to begin implementation:

---

```
You are implementing an "exa-kit" module in the existing exa-hello-world Python repo. Follow the session plan in SESSION_LOG.md (or the plan below) exactly. Work in 3 commits.

## Context
- Repo: itprodirect/exa-hello-world — Python-based, exa-py already in requirements.txt
- Existing structure: src/exa_hw/ (leave untouched), notebooks/, requirements.txt
- We're adding: src/exa_kit/ (sibling package) + tests/ + CLI commands
- Budget constraint: ~$10 Exa credits, so all defaults must be minimal

## Commit 1: Scaffold + Pure Logic

1. Update `.env.example` to contain: `EXA_API_KEY=your_exa_api_key_here`
2. Append to `.gitignore`: `.env.local` and `.env` under a `# ---- Secrets ----` section (check for duplicates first)
3. Add `click==8.1.8` to `requirements.txt` (append, keep sorted if possible)
4. Create `src/exa_kit/__init__.py` — exports: search_highlights, get_contents, find_similar, answer_with_citations, configure, get_session_total, reset_session_total
5. Create `src/exa_kit/config.py`:
   - Load EXA_API_KEY from env via python-dotenv (already in deps)
   - NEVER print/log the key; mask it in any debug output
   - Constants: DEFAULT_NUM_RESULTS=3, MAX_NUM_RESULTS=10, DEFAULT_HIGHLIGHTS_CHARS=200, BUDGET_WARN_THRESHOLD=0.50
   - `get_api_key()` function that raises RuntimeError with clear message if key missing
   - `get_defaults()` returns a dict of all defaults
6. Create `src/exa_kit/validators.py`:
   - `validate_query(q: str) -> str` — strip, min 2 chars, max 1000, raise ValueError
   - `validate_urls(urls: list[str]) -> list[str]` — 1-10 items, must be http(s), raise ValueError
   - `validate_num_results(n: int, max_override=None) -> int` — clamp 1..MAX_NUM_RESULTS
   - `validate_style(s: str) -> str` — must be in {"executive", "bullets", "tweet"}
7. Create `src/exa_kit/cost.py`:
   - Exa pricing estimates (constants): COST_PER_SEARCH=0.001, COST_PER_CONTENTS=0.003, COST_PER_FIND_SIMILAR=0.001, COST_PER_ANSWER=0.005
   - `estimate_cost(method: str, num_results: int) -> float`
   - Module-level `_session_total` accumulator with `get_session_total()`, `reset_session_total()`, and `add_to_session(amount)`
   - `log_request(method, num_results, cost_est, request_id=None)` — prints structured log to stderr
   - If session total exceeds BUDGET_WARN_THRESHOLD, print warning to stderr
8. Create `tests/__init__.py`, `tests/test_validators.py`, `tests/test_cost.py`, `tests/test_config.py`:
   - Use pytest, mock os.environ for config tests
   - Test every validator edge case (empty, too long, bad URLs, negative num, etc.)
   - Test cost estimation math and session accumulator
   - Aim for ~20+ test cases total across 3 files
9. Run: `python -m pytest tests/ -v` — must be all green before committing
10. Commit: `git add -A && git commit -m "feat: scaffold exa-kit package with config, validators, cost tracking"`

## Commit 2: Core Client + Formatters

1. Create `src/exa_kit/client.py`:
   - Import from exa_py (the Exa class)
   - Lazy-init a module-level Exa client on first call
   - `search_highlights(query, *, num_results=3, use_autoprompt=True, type="auto", category=None, start_published_date=None, highlights_chars=200, **extra) -> dict`
     Returns: {"results": [{"title", "url", "highlights", "score"}], "cost": {...}, "request_id": ...}
   - `get_contents(urls, *, text_max_chars=3000, **extra) -> dict`
     Cap to first 3 URLs by default. Returns: {"results": [{"url", "title", "text"}], "cost": {...}}
   - `find_similar(url, *, num_results=3, highlights_chars=200, **extra) -> dict`
     Returns same shape as search_highlights
   - `answer_with_citations(query, *, num_results=5, **extra) -> dict`
     Uses Exa's answer endpoint if available, or falls back to search + highlights.
     Returns: {"answer": str, "citations": [{"title", "url", "highlight"}], "cost": {...}}
   - Each function: validate inputs → merge defaults → call SDK → log cost → return structured dict
   - Wrap SDK errors in a custom `ExaKitError` (defined in client.py) with helpful messages
2. Create `src/exa_kit/formatters.py`:
   - `format_search_markdown(results_dict) -> str` — numbered list: **Title** — URL \n > highlight
   - `format_note_markdown(answer_dict, style="executive") -> str`:
     - "executive": heading + paragraph summary + ### Sources with numbered citations
     - "bullets": heading + bullet takeaways + ### Sources
     - "tweet": ≤280 char summary + 3 inline links
   - `format_json(any_dict) -> str` — json.dumps with indent=2
   - `format_cost_footer(cost_dict) -> str` — "💰 Est. cost: $X.XXX | Session total: $X.XXX"
3. Create `tests/test_formatters.py`:
   - Mock result dicts, verify markdown output structure
   - Verify JSON output is parseable
   - Verify tweet style ≤280 chars
   - Verify cost footer formatting
4. Create `tests/smoke_test_api.py`:
   - Docstring explains it's manual-only, expected cost ~$0.01
   - Has `if __name__ == "__main__":` guard
   - Runs search_highlights("Anthropic Claude") and find_similar("https://anthropic.com")
   - Prints results + session cost total
   - Skips answer_with_citations to save credits
5. Update `src/exa_kit/__init__.py` if needed
6. Run: `python -m pytest tests/ -v --ignore=tests/smoke_test_api.py` — must be all green
7. Commit: `git add -A && git commit -m "feat: add core Exa client wrapper + formatters + unit tests"`

## Commit 3: CLI + Docs

1. Create `src/exa_kit/cli/__init__.py` (empty or minimal)
2. Create `src/exa_kit/cli/search.py`:
   - Uses click
   - Command: search with positional `query` argument
   - Options: `--num`/`-n` (default 3), `--json` (flag), `--help`
   - Help text includes 2 usage examples
   - Default output: markdown-formatted search results + cost footer
   - JSON output: full structured dict
   - Add `if __name__ == "__main__":` for `python -m exa_kit.cli.search` usage
   - Also create `src/exa_kit/cli/__main__.py` or adjust so `python -m exa_kit.cli.search` works
3. Create `src/exa_kit/cli/note.py`:
   - Uses click
   - Command: note with positional `query` argument
   - Options: `--style`/`-s` (choice: executive/bullets/tweet, default executive), `--sources`/`-n` (default 5), `--json` (flag), `--help`
   - Help text includes 2 usage examples
   - Default output: styled markdown brief + citations + cost footer
   - JSON output: full structured dict
4. Create `README.md` with:
   - Project title + one-line description
   - ## Quickstart / Demo section with exact shell commands for setup, search, note, tests
   - ## API Reference — brief docstring-level description of the 4 core functions
   - ## CLI Reference — usage for both commands
   - ## Cost & Budget — explain the defaults and how to monitor spend
5. Create `SESSION_LOG.md` describing what was built, architecture decisions, how to test
6. Create `demo_checklist.md` with 3 example queries and what to verify for each
7. Verify: `python -m exa_kit.cli.search --help` works
8. Verify: `python -m exa_kit.cli.note --help` works
9. Run full test suite one final time: `python -m pytest tests/ -v --ignore=tests/smoke_test_api.py`
10. Commit: `git add -A && git commit -m "feat: add exa-search and exa-note CLI commands + docs"`

## Critical Rules
- NEVER print, log, or commit the EXA_API_KEY value
- NEVER run smoke_test_api.py during automated tests
- Use `sys.stderr` for all logging/warnings (keep stdout clean for piping)
- All CLI output must be copy/paste friendly markdown
- Test count target: 20+ unit tests across all test files
- If exa-py SDK API doesn't match assumptions, check `pip show exa-py` and read the source to adapt
```

---

*End of session plan.*
