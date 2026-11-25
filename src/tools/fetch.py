"""M1: Scrapes page text and removes HTML boilerplate using Trafilatura."""
from typing import Optional, Dict
import trafilatura


class PageFetcher:
    @staticmethod
    def fetch_url(url: str) -> Optional[Dict[str, str]]:
        """Downloads a web page and extracts clean article text (no ads or menus)."""
        try:
            downloaded = trafilatura.fetch_url(url)
            if not downloaded:
                return None
            
            extracted_text = trafilatura.extract(
                downloaded,
                include_links=False,
                include_images=False,
                output_format="txt"
            )
            
            if not extracted_text or len(extracted_text.strip()) < 100:
                return None

            return {
                "url": url,
                "content": extracted_text
            }
        except Exception as e:
            print(f"[PageFetcher] Error fetching {url}: {e}")
            return None