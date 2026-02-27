"""
Wikipedia Tool – looks up article summaries from Wikipedia.
"""

import wikipedia

TOOL_DEF = {
    "name": "wikipedia_search",
    "description": (
        "Search Wikipedia and return a summary of the most relevant article. "
        "Use this for factual questions about people, places, events, "
        "science, history, etc."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The topic to search for on Wikipedia"
            },
            "sentences": {
                "type": "integer",
                "description": "Number of summary sentences to return (default 5)"
            }
        },
        "required": ["query"],
    },
}


def execute(query: str, sentences: int = 5) -> str:
    """Search Wikipedia and return a summary."""
    try:
        results = wikipedia.search(query, results=3)
        if not results:
            return f"No Wikipedia articles found for: '{query}'"

        try:
            summary = wikipedia.summary(results[0], sentences=int(sentences))
            page = wikipedia.page(results[0])
            return (
                f"📖 **{page.title}**\n\n"
                f"{summary}\n\n"
                f"🔗 URL: {page.url}"
            )
        except wikipedia.DisambiguationError as e:
            # Try the first option from disambiguation
            if e.options:
                summary = wikipedia.summary(e.options[0], sentences=int(sentences))
                page = wikipedia.page(e.options[0])
                return (
                    f"📖 **{page.title}**\n\n"
                    f"{summary}\n\n"
                    f"🔗 URL: {page.url}"
                )
            return f"Disambiguation error for '{query}'. Options: {e.options[:5]}"
    except Exception as exc:
        return f"Wikipedia error: {exc}"
