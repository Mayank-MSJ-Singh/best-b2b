import asyncio
from duckduckgo_search import DDGS

async def search_duckduckgo(query: str, max_results: int = 10) -> list[dict]:
    """
    Search DuckDuckGo for the given query.
    Runs synchronously but is wrapped in asyncio.to_thread so it doesn't block the async loop.
    Returns a list of dictionaries with 'title', 'link', and 'snippet'.
    """
    def _search():
        try:
            with DDGS() as ddgs:
                results = []
                for result in ddgs.text(query, max_results=max_results):
                    results.append({
                        "title": result.get("title", ""),
                        "link": result.get("href", ""),
                        "snippet": result.get("body", "")
                    })
                return results
        except Exception as e:
            print(f"Error searching for {query}: {e}")
            return []

    return await asyncio.to_thread(_search)
