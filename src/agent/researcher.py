"""Module 3 (M3): Researcher Node - Searches web, fetches pages, and indexes chunks into RAG."""
from typing import Dict, Any, List
from concurrent.futures import ThreadPoolExecutor, as_completed
from src.tools.search import SearchEngine
from src.tools.fetch import PageFetcher
from src.rag.chunker import DocumentChunker
from src.rag.vector_store import ReportVectorStore
from src.agent.state import ResearchState


class ResearcherNode:
    def __init__(self, vector_store: ReportVectorStore):
        self.search_engine = SearchEngine()
        self.fetcher = PageFetcher()
        self.chunker = DocumentChunker()
        self.vector_store = vector_store

    def research(self, state: ResearchState) -> Dict[str, Any]:
        """
        Executes parallel searches and concurrent page fetching,
        chunks articles, and batch-indexes them into ChromaDB in one fast pass.
        """
        sub_questions = state.get("sub_questions", [])
        knowledge_gaps = state.get("knowledge_gaps", [])
        existing_sources = state.get("sources", [])
        seen_urls = {s["url"] for s in existing_sources if "url" in s}

        # If running after reflection, focus specifically on knowledge gaps
        queries_to_run = knowledge_gaps if knowledge_gaps else sub_questions
        print(f"\n[Researcher] Investigating {len(queries_to_run)} research queries...")

        # 1. Collect and deduplicate search items across all sub-questions
        candidates_to_fetch = []
        for q in queries_to_run:
            print(f"  -> Querying search: '{q[:60]}...'")
            search_results = self.search_engine.search(q, max_results=2)
            for item in search_results:
                url = item.get("url")
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    candidates_to_fetch.append(item)

        print(f"[Researcher] Discovered {len(candidates_to_fetch)} unique sources. Fetching concurrently...")

        # 2. Concurrently fetch all web pages in parallel threads
        downloaded_docs = []
        with ThreadPoolExecutor(max_workers=min(6, max(1, len(candidates_to_fetch)))) as executor:
            future_to_item = {
                executor.submit(self.fetcher.fetch_url, item["url"]): item
                for item in candidates_to_fetch
            }
            for future in as_completed(future_to_item):
                item = future_to_item[future]
                try:
                    doc = future.result()
                    if doc and doc.get("content"):
                        doc["title"] = item.get("title", item["url"])
                        downloaded_docs.append(doc)
                except Exception as e:
                    print(f"     [Researcher] Error fetching {item['url']}: {e}")

        # 3. Chunk and batch-index all documents into ChromaDB
        all_chunks = []
        new_sources = []
        for doc in downloaded_docs:
            chunks = self.chunker.chunk_document(doc, max_chunks=6)
            if chunks:
                all_chunks.extend(chunks)
                new_sources.append({"url": doc["url"], "title": doc.get("title", doc["url"])})

        if all_chunks:
            # Single batch insertion into ChromaDB
            self.vector_store.add_chunks(all_chunks)
            print(f"[Researcher] ✅ Indexed {len(all_chunks)} chunks across {len(new_sources)} verified sources in one batch.")

        return {
            "sources": existing_sources + new_sources,
            "knowledge_gaps": []  # Reset gaps after investigating them
        }
