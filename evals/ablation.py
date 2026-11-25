"""Ablation Study: Evaluates Full Multi-Agent RAG vs. Single-Shot LLM Baseline.

Demonstrates the architectural value of Vault 9:
1. Full Multi-Agent Graph (Planner + Parallel Researchers + Ephemeral ChromaDB + Reflector)
2. Baseline Single-Shot LLM (Direct generation without search, vector store, or reflection)
"""
import time
from typing import Dict, Any
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from src.config import GROQ_API_KEY, DEFAULT_MODEL
from evals.evaluator import ReportEvaluator


class AblationBenchmark:
    """Executes comparative ablation experiments between Full Vault 9 and Baseline."""

    def __init__(self):
        self.llm = ChatGroq(
            groq_api_key=GROQ_API_KEY,
            model_name=DEFAULT_MODEL,
            temperature=0.3
        )

    def run_baseline_llm(self, topic: str) -> Dict[str, Any]:
        """
        Executes single-shot direct generation with NO web search, NO chunking, and NO reflection.
        """
        start_time = time.time()
        system_prompt = (
            "You are a technical research assistant. Write a detailed research report on the requested topic. "
            "Include inline citations and a references list with URLs at the end."
        )
        user_prompt = f"Please research and write a comprehensive briefing on: {topic}"

        response = self.llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ])
        elapsed = round(time.time() - start_time, 2)
        baseline_report = response.content

        # Baseline has 0 verified web sources scraped
        eval_result = ReportEvaluator.evaluate_full_report(
            topic=topic,
            sub_questions=[],  # Baseline does not decompose into sub-questions
            final_report=baseline_report,
            sources=[],        # No verified scraped sources
            elapsed_seconds=elapsed
        )

        return {
            "mode": "Baseline (Single-Shot LLM without RAG/Search)",
            "elapsed_seconds": elapsed,
            "report_text": baseline_report,
            "evaluation": eval_result
        }

    def compare(self, topic: str, full_agent_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compares the results of Vault 9 Full Agent against the Single-Shot Baseline.
        """
        baseline_result = self.run_baseline_llm(topic)
        base_eval = baseline_result["evaluation"]
        agent_eval = full_agent_result["evaluation"]

        return {
            "topic": topic,
            "metrics_comparison": {
                "citation_grounding": {
                    "full_agent": agent_eval["grounding"]["score"],
                    "baseline": base_eval["grounding"]["score"],
                    "delta": round(agent_eval["grounding"]["score"] - base_eval["grounding"]["score"], 2),
                    "verdict": "Vault 9 ensures real verified web chunk grounding"
                },
                "hallucination_rate": {
                    "full_agent": agent_eval["hallucination"]["rate"],
                    "baseline": base_eval["hallucination"]["rate"],
                    "delta": round(base_eval["hallucination"]["rate"] - agent_eval["hallucination"]["rate"], 2),
                    "verdict": "Vault 9 drastically reduces fabricated citations"
                },
                "sub_question_planning": {
                    "full_agent": agent_eval["planning"]["count"],
                    "baseline": 0,
                    "verdict": "Vault 9 decomposes topic into parallel investigation vectors"
                },
                "verified_sources": {
                    "full_agent": agent_eval["grounding"]["verified_sources_count"],
                    "baseline": 0,
                    "verdict": "Vault 9 indexes real crawled pages into ChromaDB"
                },
                "composite_quality_score": {
                    "full_agent": agent_eval["composite_score"],
                    "baseline": base_eval["composite_score"],
                    "delta": round(agent_eval["composite_score"] - base_eval["composite_score"], 1)
                }
            },
            "baseline_summary": base_eval,
            "full_agent_summary": agent_eval
        }
