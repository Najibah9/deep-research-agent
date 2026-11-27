"""M1: Search tool integrating Tavily API."""
from typing import List, Dict, Any
from tavily import TavilyClient
from src.config import TAVILY_API_KEY


class SearchEngine:
    def __init__(self, api_key: str = TAVILY_API_KEY):
        if not api_key:
            raise ValueError("TAVILY_API_KEY is missing! Please paste it in your .env file.")
        self.client = TavilyClient(api_key=api_key)

    def search(self, query: str, max_results: int = 2, search_depth: str = "basic") -> List[Dict[str, Any]]:
        """
        Executes a web search and returns titles, URLs, and pre-extracted article content.
        Uses search_depth='basic' for sub-second responses (~600ms).
        """
        try:
            response = self.client.search(
                query=query,
                search_depth=search_depth,
                max_results=max_results,
            )
            results = []
            for item in response.get("results", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "snippet": item.get("content", "")
                })
            return results
        except Exception as e:
            print(f"[SearchEngine] Error searching for '{query}': {e}")
            return []