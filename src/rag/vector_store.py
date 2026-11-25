"""Module 2 (M2): Per-report ChromaDB vector index for citation grounding."""
from typing import List, Dict, Any
import chromadb
from chromadb.utils import embedding_functions


class ReportVectorStore:
    def __init__(self, collection_name: str = "current_research"):
        """
        Initializes an in-memory or ephemeral ChromaDB collection for the research run.
        Uses Chroma's default sentence-transformer embedding function locally.
        """
        self.client = chromadb.Client()
        self.embedding_fn = embedding_functions.DefaultEmbeddingFunction()
        
        # Reset collection if it already exists for a fresh report run
        try:
            self.client.delete_collection(name=collection_name)
        except Exception:
            pass

        self.collection = self.client.create_collection(
            name=collection_name,
            embedding_function=self.embedding_fn
        )

    def add_chunks(self, chunks: List[Dict[str, Any]]) -> int:
        """Adds chunked documents to the vector store."""
        if not chunks:
            return 0

        documents = []
        metadatas = []
        ids = []

        for i, chunk in enumerate(chunks):
            documents.append(chunk["text"])
            metadatas.append(chunk["metadata"])
            # Ensure unique IDs across sources
            ids.append(f"{chunk['metadata']['source_url']}_{i}")

        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        return len(documents)

    def query(self, query_text: str, top_k: int = 4) -> List[Dict[str, Any]]:
        """
        Retrieves top_k relevant text chunks for a question.
        Returns text and source metadata for citation.
        """
        results = self.collection.query(
            query_texts=[query_text],
            n_results=top_k
        )

        retrieved = []
        if results and results.get("documents"):
            docs = results["documents"][0]
            metas = results["metadatas"][0]
            for doc_text, meta in zip(docs, metas):
                retrieved.append({
                    "text": doc_text,
                    "source_url": meta.get("source_url", ""),
                    "title": meta.get("title", "")
                })

        return retrieved