"""Collects information from the web: DuckDuckGo first, Wikipedia as a fallback."""
import requests

HEADERS = {"User-Agent": "ai-ppt-agent/1.0 (student project)"}


def _duckduckgo(query, n):
    from ddgs import DDGS
    return [{"title": r["title"], "url": r["href"], "text": r["body"]}
            for r in DDGS().text(query, max_results=n)]


def _wikipedia(query, n):
    r = requests.get("https://en.wikipedia.org/w/api.php", headers=HEADERS, timeout=20, params={
        "action": "query", "format": "json", "generator": "search", "gsrsearch": query,
        "gsrlimit": n, "prop": "extracts|info", "exintro": 1, "explaintext": 1,
        "exlimit": "max", "inprop": "url"})
    r.raise_for_status()
    pages = r.json().get("query", {}).get("pages", {}).values()
    return [{"title": p["title"], "url": p["fullurl"], "text": p.get("extract", "")[:1500]}
            for p in sorted(pages, key=lambda p: p["index"])]


def search(query: str, n: int = 5) -> list[dict]:
    for source in (_duckduckgo, _wikipedia):
        try:
            results = [x for x in source(query, n) if x["text"]]
            if results:
                return results
        except Exception as e:  # a failed search should not crash the whole run
            print(f"  ({source.__name__[1:]} search failed: {e})")
    return []
