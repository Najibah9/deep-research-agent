"""Module 3 (M3): Writer Node - Synthesizes grounded, cited Markdown reports from RAG chunks."""
from typing import Dict, Any, List
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from src.config import GROQ_API_KEY, DEFAULT_MODEL
from src.rag.vector_store import ReportVectorStore
from src.agent.state import ResearchState


class WriterNode:
    def __init__(self, vector_store: ReportVectorStore):
        self.vector_store = vector_store
        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model_name=DEFAULT_MODEL,
            temperature=0.3
        )
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "You are an expert research analyst writing a comprehensive, deeply technical briefing.\n"
                "You will be provided with retrieved source chunks from real web pages.\n\n"
                "STRICT GROUNDING RULES:\n"
                "1. Base all facts, statistics, and findings ONLY on the provided source chunks.\n"
                "2. Every key factual claim MUST have an inline footnote citation, e.g., '[^1]', '[^2]'.\n"
                "3. At the end of the report, provide a '## References' section listing each cited footnote "
                "with its URL and title.\n"
                "4. Format in clean, publication-ready GitHub-flavored Markdown with clear headings."
            )),
            ("user", (
                "Research Topic: {topic}\n\n"
                "Retrieved Source Chunks:\n"
                "{context}\n\n"
                "Please generate the complete, comprehensive cited report now."
            ))
        ])
        self.chain = self.prompt | self.llm

    def write(self, state: ResearchState) -> Dict[str, Any]:
        """Queries RAG for each sub-question and generates the final cited Markdown report."""
        topic = state.get("topic", "")
        sub_questions = state.get("sub_questions", [])
        
        print(f"\n[Writer] Retrieving verified chunks for {len(sub_questions)} sections...")
        
        # Retrieve relevant chunks for each sub-question
        all_retrieved = []
        source_map = {}
        source_idx = 1
        
        for q in sub_questions:
            chunks = self.vector_store.query(q, top_k=2)
            all_retrieved.extend(chunks)

        # Build context string with numbered sources
        context_parts = []
        for c in all_retrieved:
            url = c["source_url"]
            if url not in source_map:
                source_map[url] = source_idx
                source_idx += 1
            sid = source_map[url]
            context_parts.append(f"[Source [^{sid}] | URL: {url} | Title: {c['title']}]:\n{c['text']}\n")

        context_str = "\n".join(context_parts)
        
        print(f"[Writer] Synthesizing report using {len(source_map)} unique verified sources...")
        response = self.chain.invoke({
            "topic": topic,
            "context": context_str
        })
        
        report_text = response.content
        return {
            "final_report": report_text
        }
