"""M1 & M5: Scrapes page text using Trafilatura with MCP Browser Automation fallback."""
from typing import Optional, Dict
import trafilatura
from src.mcp_server.client import BrowserAutomationMCPClient

# Instantiate singleton MCP client for peer agent tool calling
mcp_browser_client = BrowserAutomationMCPClient()


class PageFetcher:
    @staticmethod
    def fetch_url(url: str, mcp_client: BrowserAutomationMCPClient = None) -> Optional[Dict[str, str]]:
        """
        Downloads a web page and extracts clean article text.
        1. Fast Path: Uses Trafilatura for fast static HTML extraction.
        2. Fallback Path (Deliverable 5): If static extraction yields insufficient text
           (<100 chars, e.g. JavaScript SPA), invokes the Browser Automation Agent's
           'extract_page_data' tool via MCP.
        """
        client = mcp_client or mcp_browser_client
        extracted_text = None

        # 1. Primary Static Extraction with Trafilatura
        try:
            downloaded = trafilatura.fetch_url(url)
            if downloaded:
                extracted_text = trafilatura.extract(
                    downloaded,
                    include_links=False,
                    include_images=False,
                    output_format="txt"
                )
        except Exception as e:
            print(f"[PageFetcher] Trafilatura fetch error for {url}: {e}")

        # If static extraction succeeded with substantive content (>= 100 chars)
        if extracted_text and len(extracted_text.strip()) >= 100:
            return {
                "url": url,
                "content": extracted_text.strip(),
                "extraction_method": "trafilatura_static"
            }

        # 2. Fallback: JavaScript-Heavy Site -> Call Browser Automation MCP Agent
        print(f"[PageFetcher] Static fetch yielded insufficient content for {url}. Attempting Browser Agent MCP fallback...")
        try:
            mcp_result = client.extract_page_data(url)
            if mcp_result and len(mcp_result.get("content", "").strip()) >= 50:
                print(f"[PageFetcher] ✅ Successfully extracted content via Browser Automation MCP for {url}!")
                return {
                    "url": url,
                    "content": mcp_result["content"],
                    "extraction_method": "mcp_browser_automation"
                }
        except Exception as e:
            print(f"[PageFetcher] Browser MCP fallback error for {url}: {e}")

        return None