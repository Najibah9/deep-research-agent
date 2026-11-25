"""Module 3 (M3): Researcher Node - Searches web, fetches pages, and indexes chunks into RAG."""
from typing import Dict, Any, List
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
        Executes parallel or sequential searches for all sub-questions,
        fetches raw page text, chunks it, and indexes it into ChromaDB.
        """
        sub_questions = state.get("sub_questions", [])
        knowledge_gaps = state.get("knowledge_gaps", [])
        
        # If running after reflection, focus specifically on knowledge gaps
        queries_to_run = knowledge_gaps if knowledge_gaps else sub_questions
        
        print(f"\n[Researcher] Investigating {len(queries_to_run)} research queries...")
        new_sources = []
        
        for q in queries_to_run:
            print(f"  -> Searching: '{q}'...")
            search_results = self.search_engine.search(q, max_results=2)
            
            for item in search_results:
                url = item["url"]
                title = item["title"]
                
                # Fetch clean body text
                doc = self.fetcher.fetch_url(url)
                if doc and doc.get("content"):
                    doc["title"] = title
                    # Chunk text preserving metadata
                    chunks = self.chunker.chunk_document(doc)
                    if chunks:
                        # Index into ChromaDB
                        self.vector_store.add_chunks(chunks)
                        new_sources.append({"url": url, "title": title})
                        print(f"     ✅ Indexed {len(chunks)} chunks from: {title[:40]}...")

        return {
            "sources": new_sources,
            "knowledge_gaps": []  # Reset gaps after investigating them
        }
