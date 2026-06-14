from typing import Any, Optional

import httpx
from duckduckgo_search import DDGS

from backend.config import get_settings

settings = get_settings()


class WebSearchIntegration:
    def __init__(self):
        pass

    def search(self, query: str, num_results: int = 10) -> list[dict[str, Any]]:
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=num_results))
                return [
                    {
                        "title": r.get("title", ""),
                        "url": r.get("href", ""),
                        "snippet": r.get("body", ""),
                    }
                    for r in results
                ]
        except Exception as e:
            return [{"error": str(e), "query": query}]

    def search_news(self, query: str, num_results: int = 10) -> list[dict[str, Any]]:
        try:
            with DDGS() as ddgs:
                results = list(ddgs.news(query, max_results=num_results))
                return [
                    {
                        "title": r.get("title", ""),
                        "url": r.get("url", ""),
                        "source": r.get("source", ""),
                        "date": r.get("date", ""),
                        "snippet": r.get("body", ""),
                    }
                    for r in results
                ]
        except Exception as e:
            return [{"error": str(e), "query": query}]

    def search_images(self, query: str, num_results: int = 10) -> list[dict[str, Any]]:
        try:
            with DDGS() as ddgs:
                results = list(ddgs.images(query, max_results=num_results))
                return [
                    {
                        "title": r.get("title", ""),
                        "url": r.get("image", ""),
                        "source": r.get("source", ""),
                    }
                    for r in results
                ]
        except Exception as e:
            return [{"error": str(e), "query": query}]


web_search_integration = WebSearchIntegration()
