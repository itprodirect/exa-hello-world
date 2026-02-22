"""Configuration and defaults for exa-kit."""

import os

from dotenv import load_dotenv

load_dotenv()

# Defaults — kept minimal to conserve Exa credits
DEFAULT_NUM_RESULTS = 3
MAX_NUM_RESULTS = 10
DEFAULT_HIGHLIGHTS_CHARS = 200
BUDGET_WARN_THRESHOLD = 0.50

_overrides: dict = {}


def get_api_key() -> str:
    key = _overrides.get("api_key") or os.environ.get("EXA_API_KEY")
    if not key:
        raise RuntimeError(
            "EXA_API_KEY is not set. "
            "Set it in your environment or in a .env file."
        )
    return key


def configure(**kwargs):
    """Override defaults at runtime (e.g. configure(api_key='...'))."""
    _overrides.update(kwargs)


def get_defaults() -> dict:
    return {
        "num_results": DEFAULT_NUM_RESULTS,
        "max_num_results": MAX_NUM_RESULTS,
        "highlights_chars": DEFAULT_HIGHLIGHTS_CHARS,
        "budget_warn_threshold": BUDGET_WARN_THRESHOLD,
    }
