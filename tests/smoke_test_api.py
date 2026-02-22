"""Manual smoke test for exa-kit against the live Exa API.

DO NOT run this in CI or automated test suites.
Expected cost: ~$0.01 per run.

Usage:
    PYTHONPATH=src python tests/smoke_test_api.py
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))


def main():
    from exa_kit import search_highlights, find_similar, get_session_total

    print("=== search_highlights ===")
    results = search_highlights("Anthropic Claude")
    for r in results["results"]:
        print(f"  {r['title']}: {r['url']}")
    print(f"  cost: {results['cost']}")

    print()
    print("=== find_similar ===")
    similar = find_similar("https://anthropic.com")
    for r in similar["results"]:
        print(f"  {r['title']}: {r['url']}")
    print(f"  cost: {similar['cost']}")

    print()
    print(f"Session total: ${get_session_total():.4f}")


if __name__ == "__main__":
    main()
