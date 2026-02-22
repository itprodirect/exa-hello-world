"""Cost estimation and session tracking for exa-kit."""

import sys
import uuid

from exa_kit.config import BUDGET_WARN_THRESHOLD

# Exa pricing estimates (USD)
COST_PER_SEARCH = 0.001
COST_PER_CONTENTS = 0.003
COST_PER_FIND_SIMILAR = 0.001
COST_PER_ANSWER = 0.005

_METHOD_COSTS = {
    "search": COST_PER_SEARCH,
    "contents": COST_PER_CONTENTS,
    "find_similar": COST_PER_FIND_SIMILAR,
    "answer": COST_PER_ANSWER,
}

_session_total: float = 0.0


def estimate_cost(method: str, num_results: int) -> float:
    base = _METHOD_COSTS.get(method, 0.0)
    return base * max(num_results, 1)


def get_session_total() -> float:
    return _session_total


def reset_session_total() -> None:
    global _session_total
    _session_total = 0.0


def add_to_session(amount: float) -> None:
    global _session_total
    _session_total += amount
    if _session_total >= BUDGET_WARN_THRESHOLD:
        print(
            f"[exa-kit] WARNING: Session cost ${_session_total:.3f} "
            f"exceeds threshold ${BUDGET_WARN_THRESHOLD:.2f}",
            file=sys.stderr,
        )


def log_request(method: str, num_results: int, cost_est: float, request_id: str | None = None) -> None:
    rid = request_id or uuid.uuid4().hex[:8]
    print(
        f"[exa-kit] {method} num_results={num_results} "
        f"cost=${cost_est:.4f} session=${_session_total:.4f} rid={rid}",
        file=sys.stderr,
    )
