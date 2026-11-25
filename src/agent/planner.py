"""Module 3 (M3): Planner Node - Decomposes research topics into sub-questions."""
from typing import List, Dict, Any
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from src.config import GROQ_API_KEY, DEFAULT_MODEL
from src.agent.state import ResearchState


class ResearchPlan(BaseModel):
    sub_questions: List[str] = Field(
        description="List of 3 to 4 focused research sub-questions investigating the topic."
    )


class PlannerNode:
    def __init__(self):
        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model_name=DEFAULT_MODEL,
            temperature=0.2
        )
        self.parser = JsonOutputParser(pydantic_object=ResearchPlan)
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "You are an expert technical research planner. Given a research topic, "
                "break it down into 3 specific, non-overlapping sub-questions that must be investigated "
                "to produce a thorough, high-quality cited report.\n\n"
                "{format_instructions}"
            )),
            ("user", "Research Topic: {topic}")
        ]).partial(format_instructions=self.parser.get_format_instructions())

        self.chain = self.prompt | self.llm | self.parser

    def plan(self, state: ResearchState) -> Dict[str, Any]:
        """LangGraph node function that creates the initial research plan."""
        topic = state.get("topic", "")
        print(f"\n[Planner] Formulating research plan for: '{topic}'...")
        
        try:
            result = self.chain.invoke({"topic": topic})
            sub_questions = result.get("sub_questions", [])
            print(f"[Planner] Generated {len(sub_questions)} sub-questions:")
            for i, q in enumerate(sub_questions, 1):
                print(f"  {i}. {q}")
            return {
                "sub_questions": sub_questions,
                "iteration": 0,
                "sources": []
            }
        except Exception as e:
            print(f"[Planner] Error during planning: {e}. Falling back to default.")
            return {
                "sub_questions": [
                    f"Core concepts and architectural overview of {topic}",
                    f"Current industry benchmarks and practical applications of {topic}",
                    f"Key challenges, trade-offs, and future directions for {topic}"
                ],
                "iteration": 0,
                "sources": []
            }
