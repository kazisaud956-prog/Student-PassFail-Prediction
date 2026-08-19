import os
from typing import Optional
from rich.console import Console

console = Console()


def perform_web_search(query: str, max_results: int = 5) -> str:
    """Perform a web search using Tavily API if TAVILY_API_KEY is configured.

    Returns formatted search results or a fallback message if unavailable.
    """
    tavily_api_key = os.getenv("TAVILY_API_KEY")

    if not tavily_api_key:
        console.print(
            "[dim yellow][Tools] TAVILY_API_KEY not found. Skipping live web search.[/dim yellow]"
        )
        return "Live web search disabled (TAVILY_API_KEY not set). Using internal knowledge base."

    try:
        from tavily import TavilyClient

        tavily = TavilyClient(api_key=tavily_api_key)
        response = tavily.search(query=query, max_results=max_results)

        results = response.get("results", [])
        if not results:
            return f"No relevant web search results found for: {query}"

        formatted_results = []
        for i, res in enumerate(results, start=1):
            title = res.get("title", "No Title")
            url = res.get("url", "No URL")
            snippet = res.get("content", "No Content")
            formatted_results.append(
                f"[{i}] {title}\nURL: {url}\nSnippet: {snippet}\n"
            )

        return "\n".join(formatted_results)

    except ImportError:
        console.print(
            "[dim red][Tools] tavily-python is not installed. Install with `pip install tavily-python`.[/dim red]"
        )
        return "Tavily search package not installed. Using internal knowledge base."
    except Exception as e:
        console.print(f"[dim red][Tools] Web search error: {e}[/dim red]")
        return f"Web search error encountered: {str(e)}. Using internal knowledge base."
