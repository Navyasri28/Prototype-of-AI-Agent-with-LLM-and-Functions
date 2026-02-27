"""
Web Search Tool – performs internet searches via DuckDuckGo.
No API key required.
"""

from duckduckgo_search import DDGS

TOOL_DEF = {
    "name": "web_search",
    "description": (
        "Search the internet using DuckDuckGo and return the top results. "
        "Use this when the user asks about recent events, real-time data, "
        "or anything that requires up-to-date information from the web."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The search query string"
            },
            "max_results": {
                "type": "integer",
                "description": "Maximum number of results to return (default 5)"
            }
        },
        "required": ["query"],
    },
}


def execute(query: str, max_results: int = 5) -> str:
    """Search DuckDuckGo and return formatted results."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))

        if not results:
            return f"No results found for: '{query}'"

        lines = []
        for i, r in enumerate(results, 1):
            title = r.get("title", "No title")
            body = r.get("body", "No snippet")
            href = r.get("href", "")
            lines.append(f"{i}. **{title}**\n   {body}\n   URL: {href}")

        return "\n\n".join(lines)
    except Exception as exc:
        return f"Search error: {exc}"
