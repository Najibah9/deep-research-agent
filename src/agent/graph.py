"""Module 3 (M3): LangGraph Orchestrator - Compiles the cyclical multi-agent graph."""
from typing import Literal
from langgraph.graph import StateGraph, START, END
from src.agent.state import ResearchState
from src.agent.planner import PlannerNode
from src.agent.researcher import ResearcherNode
from src.agent.writer import WriterNode
from src.agent.reflector import ReflectorNode
from src.rag.vector_store import ReportVectorStore


def create_research_graph(vector_store: ReportVectorStore = None, max_iterations: int = 0):
    """
    Builds and compiles the full LangGraph research workflow:
    START -> Planner -> Researcher -> Writer -> Reflector -> (Loop or END)
    By default max_iterations=0 activates Turbo Mode (sub-15s direct synthesis).
    """
    if vector_store is None:
        vector_store = ReportVectorStore()

    # Instantiate nodes
    planner = PlannerNode()
    researcher = ResearcherNode(vector_store=vector_store)
    writer = WriterNode(vector_store=vector_store)
    reflector = ReflectorNode(max_iterations=max_iterations)

    # Initialize graph with typed state
    workflow = StateGraph(ResearchState)

    # Add agent nodes
    workflow.add_node("planner", planner.plan)
    workflow.add_node("researcher", researcher.research)
    workflow.add_node("writer", writer.write)
    workflow.add_node("reflector", reflector.reflect)

    # Define execution edges
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "researcher")
    workflow.add_edge("researcher", "writer")
    workflow.add_edge("writer", "reflector")

    # Conditional reflection edge: loop back to researcher if gaps found, else terminate
    def should_continue(state: ResearchState) -> Literal["researcher", "__end__"]:
        gaps = state.get("knowledge_gaps", [])
        if gaps and len(gaps) > 0:
            return "researcher"
        return END

    workflow.add_conditional_edges("reflector", should_continue)

    return workflow.compile()
