"""Module 2 (M2) Verification Test: Chunker + ChromaDB Vector Store."""
from src.rag.chunker import DocumentChunker
from src.rag.vector_store import ReportVectorStore


def main():
    print("=== Testing M2: Document Chunker & ChromaDB Vector Store ===")
    
    # 1. Initialize
    chunker = DocumentChunker(chunk_size=250, chunk_overlap=50)
    store = ReportVectorStore(collection_name="test_collection")

    # 2. Sample document
    sample_doc = {
        "url": "https://langchain.com/blog/agents",
        "title": "LangGraph Multi-Agent Architecture",
        "content": (
            "LangGraph is a library designed for building stateful, multi-actor applications with LLMs. "
            "Unlike traditional DAG workflows, LangGraph supports cyclical graphs, human-in-the-loop inspection, "
            "and multi-agent collaboration with fine-grained state management.\n\n"
            "In deep research AI systems, LangGraph coordinates parallel sub-agents where each worker researches "
            "a specific sub-question. Once complete, findings are consolidated by a writer agent into a cited report."
        )
    }

    # 3. Chunk document
    print("1. Chunking sample document...")
    chunks = chunker.chunk_document(sample_doc)
    print(f"✅ Generated {len(chunks)} chunks.")
    for i, c in enumerate(chunks):
        print(f"   [Chunk {i}] ID: {c['chunk_id']}")

    # 4. Add to vector store
    print("\n2. Embedding and indexing chunks into ChromaDB...")
    num_added = store.add_chunks(chunks)
    print(f"✅ Indexed {num_added} chunks successfully.")

    # 5. Query the vector store
    test_query = "How does LangGraph coordinate parallel workers in deep research?"
    print(f"\n3. Querying Vector Store for: '{test_query}'...")
    results = store.query(test_query, top_k=1)

    if results:
        top_match = results[0]
        print(f"✅ Retrieved Match from Source: {top_match['source_url']}")
        print(f"   Content: {top_match['text'][:200]}...")
    else:
        print("❌ No matching chunks retrieved.")


if __name__ == "__main__":
    main()
