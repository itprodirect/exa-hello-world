"""File-based response cache for Exa API calls.

Caches API responses to disk so identical queries don't spend credits twice.
Cache is keyed by (method, query/url, sorted options hash).
Default TTL: 24 hours. Stored in .exa_cache/ (gitignored).
"""

import hashlib
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

CACHE_DIR = Path(".exa_cache")


def _make_key(method: str, query_or_url: str, options: dict) -> str:
    payload = json.dumps(
        {"method": method, "query": query_or_url, "options": options},
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


def _ensure_dir() -> Path:
    CACHE_DIR.mkdir(exist_ok=True)
    return CACHE_DIR


def cache_get(key: str) -> dict | None:
    path = CACHE_DIR / f"{key}.json"
    if not path.exists():
        return None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None

    ts = datetime.fromisoformat(raw["timestamp"])
    ttl = raw.get("ttl_hours", 24)
    age_hours = (datetime.now(timezone.utc) - ts).total_seconds() / 3600
    if age_hours > ttl:
        return None
    return raw["data"]


def cache_set(key: str, data: dict, ttl_hours: int = 24) -> None:
    _ensure_dir()
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "ttl_hours": ttl_hours,
        "data": data,
    }
    target = CACHE_DIR / f"{key}.json"
    # Thread-safe write via tempfile + rename
    fd, tmp_path = tempfile.mkstemp(dir=str(CACHE_DIR), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(entry, f, ensure_ascii=False)
        os.replace(tmp_path, str(target))
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def cache_clear() -> int:
    if not CACHE_DIR.exists():
        return 0
    count = 0
    for f in CACHE_DIR.glob("*.json"):
        f.unlink()
        count += 1
    return count


def cache_status() -> dict:
    if not CACHE_DIR.exists():
        return {"entries": 0, "total_bytes": 0, "oldest": None, "newest": None}
    files = list(CACHE_DIR.glob("*.json"))
    if not files:
        return {"entries": 0, "total_bytes": 0, "oldest": None, "newest": None}
    total_bytes = sum(f.stat().st_size for f in files)
    mtimes = [f.stat().st_mtime for f in files]
    oldest = datetime.fromtimestamp(min(mtimes), tz=timezone.utc).isoformat()
    newest = datetime.fromtimestamp(max(mtimes), tz=timezone.utc).isoformat()
    return {
        "entries": len(files),
        "total_bytes": total_bytes,
        "oldest": oldest,
        "newest": newest,
    }


def cached_call(method: str, query_or_url: str, options: dict, api_fn, ttl_hours: int = 24) -> tuple[dict, bool]:
    """Check cache first, call API on miss. Returns (result, was_cached)."""
    key = _make_key(method, query_or_url, options)

    hit = cache_get(key)
    if hit is not None:
        try:
            entry = json.loads((CACHE_DIR / f"{key}.json").read_text(encoding="utf-8"))
            ts = datetime.fromisoformat(entry["timestamp"])
            age_h = (datetime.now(timezone.utc) - ts).total_seconds() / 3600
        except Exception:
            age_h = 0.0
        print(
            f"[exa-kit] CACHE HIT method={method} key={key} age={age_h:.1f}h",
            file=sys.stderr,
        )
        return hit, True

    print(
        f"[exa-kit] CACHE MISS method={method} key={key} -> calling API",
        file=sys.stderr,
    )
    result = api_fn()
    cache_set(key, result, ttl_hours=ttl_hours)
    return result, False
