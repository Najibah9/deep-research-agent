from src.tools.search import SearchEngine
from src.tools.fetch import PageFetcher

def main():
    print("=== Testing Search & Fetch ===")
    searcher = SearchEngine()
    
    query = "AI agents deep research 2026"
    print(f"1. Searching for: '{query}'...")
    results = searcher.search(query, max_results=3)
    
    if not results:
        print("❌ No results. Check your TAVILY_API_KEY in .env.")
        return

    for i, res in enumerate(results, 1):
        print(f"[{i}] {res['title']}\n    URL: {res['url']}")

    print("\n2. Fetching content from the first result...")
    first_url = results[0]["url"]
    page = PageFetcher.fetch_url(first_url)

    if page:
        print(f"✅ Successfully extracted {len(page['content'])} characters from:\n{first_url}")
        print("\nSnippet preview:")
        print(page['content'][:250].replace('\n', ' ') + "...")
    else:
        print("⚠️ Could not scrape text from this specific URL (site might block scrapers).")

if __name__ == "__main__":
    main()
