"""Module 2 (M2): Document chunking and metadata preservation for RAG."""
from typing import List, Dict, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.config import CHUNK_SIZE, CHUNK_OVERLAP


class DocumentChunker:
    def __init__(self, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP):
        """
        Splits raw documents into smaller chunks for vector indexing.
        Preserves source URL and metadata for exact citation grounding.
        """
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
            keep_separator=True
        )

    def chunk_document(self, doc: Dict[str, Any], max_chunks: int = 6) -> List[Dict[str, Any]]:
        """
        Splits a single document into chunks with citation metadata.
        Caps chunks to max_chunks (default 6) to keep vector embedding fast and focused.
        Expected doc: {"url": "...", "title": "...", "content": "..."}
        """
        raw_text = doc.get("content", "").strip()
        url = doc.get("url", "unknown_source")
        title = doc.get("title", "Untitled Document")

        if not raw_text:
            return []

        chunks = self.splitter.split_text(raw_text)
        # Cap chunks to avoid embedding massive 50-page PDFs/academic papers on CPU
        if max_chunks and len(chunks) > max_chunks:
            chunks = chunks[:max_chunks]

        result = []
        for idx, text in enumerate(chunks):
            result.append({
                "chunk_id": f"{url}#chunk-{idx}",
                "text": text,
                "metadata": {
                    "source_url": url,
                    "title": title,
                    "chunk_index": idx,
                    "total_chunks": len(chunks)
                }
            })
        return result

    def chunk_documents(self, docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Splits a batch of documents."""
        all_chunks = []
        for doc in docs:
            all_chunks.extend(self.chunk_document(doc))
        return all_chunks