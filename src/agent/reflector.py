"""Module 3 (M3): Reflector Node - Evaluates draft report for gaps and triggers follow-up research."""
from typing import Dict, Any, List
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from src.config import GROQ_API_KEY, DEFAULT_MODEL
from src.agent.state import ResearchState


class ReflectionOutput(BaseModel):
    gaps_found: bool = Field(description="True if critical knowledge gaps exist, False otherwise.")
    followup_queries: List[str] = Field(
        default_factory=list,
        description="1 to 2 targeted follow-up search queries to fill the identified gaps."
    )


class ReflectorNode:
    def __init__(self, max_iterations: int = 1):
        self.max_iterations = max_iterations
        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model_name=DEFAULT_MODEL,
            temperature=0.2
        )
        self.parser = JsonOutputParser(pydantic_object=ReflectionOutput)
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "You are an expert editorial reviewer. Critically assess the drafted report. "
                "Determine if there are critical missing perspectives, ungrounded claims, or important "
                "technical gaps that require one more targeted web search.\n\n"
                "{format_instructions}"
            )),
            ("user", (
                "Original Topic: {topic}\n\n"
                "Drafted Report:\n"
                "{report}"
            ))
        ]).partial(format_instructions=self.parser.get_format_instructions())

        self.chain = self.prompt | self.llm | self.parser

    def reflect(self, state: ResearchState) -> Dict[str, Any]:
        """LangGraph node function to check for report gaps."""
        iteration = state.get("iteration", 0)
        report = state.get("final_report", "")
        topic = state.get("topic", "")

        # Stop reflecting once we reach max iterations (prevents runaway costs)
        if iteration >= self.max_iterations:
            print(f"\n[Reflector] Reached maximum reflection limit ({self.max_iterations}). Finalizing report.")
            return {"knowledge_gaps": [], "iteration": iteration + 1}

        print(f"\n[Reflector] Analyzing draft for knowledge gaps (Iteration {iteration + 1}/{self.max_iterations})...")
        try:
            result = self.chain.invoke({"topic": topic, "report": report[:3000]})
            gaps_found = result.get("gaps_found", False)
            followup_queries = result.get("followup_queries", [])

            if gaps_found and followup_queries:
                print(f"[Reflector] Gaps detected! Disagreeing with draft completeness. Need follow-ups:")
                for q in followup_queries:
                    print(f"  -> Follow-up: '{q}'")
                return {
                    "knowledge_gaps": followup_queries,
                    "iteration": iteration + 1
                }
            else:
                print("[Reflector] Report is thorough and well-cited. No further searches needed.")
                return {"knowledge_gaps": [], "iteration": iteration + 1}
        except Exception as e:
            print(f"[Reflector] Reflection parsing skipped: {e}. Finalizing.")
            return {"knowledge_gaps": [], "iteration": iteration + 1}
