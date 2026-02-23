"""Output formatters for exa-kit results."""

import json

from exa_kit.cost import get_session_total


def format_search_markdown(results_dict: dict) -> str:
    lines = []
    for i, r in enumerate(results_dict.get("results", []), 1):
        title = r.get("title", "Untitled")
        url = r.get("url", "")
        highlights = r.get("highlights", [])
        hl_text = highlights[0] if highlights else ""
        lines.append(f"{i}. **{title}** — {url}")
        if hl_text:
            lines.append(f"   > {hl_text}")
        lines.append("")
    return "\n".join(lines)


def format_note_markdown(answer_dict: dict, style: str = "executive") -> str:
    answer = answer_dict.get("answer", "")
    citations = answer_dict.get("citations", [])

    if style == "tweet":
        # Trim to 280 chars, append up to 3 inline links
        links = " ".join(c.get("url", "") for c in citations[:3])
        budget = 280 - len(links) - 1 if links else 280
        body = answer[:budget]
        if len(answer) > budget:
            body = body[: budget - 1] + "\u2026"
        return f"{body} {links}".strip()

    if style == "bullets":
        lines = ["# Research Brief", ""]
        for sentence in answer.split(". "):
            sentence = sentence.strip().rstrip(".")
            if sentence:
                lines.append(f"- {sentence}")
        lines.append("")
    else:  # executive
        lines = ["# Research Brief", "", answer, ""]

    if citations:
        lines.append("### Sources")
        lines.append("")
        for i, c in enumerate(citations, 1):
            title = c.get("title") or c.get("url", "")
            url = c.get("url", "")
            lines.append(f"{i}. [{title}]({url})")
        lines.append("")

    return "\n".join(lines)


def format_json(any_dict: dict) -> str:
    return json.dumps(any_dict, indent=2, ensure_ascii=False)


def format_cost_footer(cost_dict: dict) -> str:
    est = cost_dict.get("estimated", 0.0)
    total_cost = cost_dict.get("total", est)
    session = get_session_total()
    return f"\U0001f4b0 Est. cost: ${total_cost:.3f} | Session total: ${session:.3f}"
