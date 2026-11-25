"""Module 5 (M5): Model Context Protocol (MCP) Server using FastMCP.
Exposes deep research tools for consumption by peer agents and Claude Desktop.
"""
from typing import List, Dict, Any
from fastmcp import FastMCP
from src.agent.graph import create_research_graph

# Initialize FastMCP Server with Capstone identity
mcp = FastMCP("DeepResearchAgent")

# Cache completed reports in memory for cross-tool retrieval
report_cache: Dict[str, Dict[str, Any]] = {}


@mcp.tool()
def research_topic(topic: str) -> str:
    """
    Conducts autonomous deep research on a topic using web searches, RAG, and gap reflection.
    Returns a comprehensive, publication-ready Markdown report with inline citations.

    Args:
        topic: The technical or market research topic to investigate deeply.
    """
    print(f"\n[MCP Server] 'research_topic' invoked for: '{topic}'")
    agent = create_research_graph()

    initial_state = {
        "topic": topic,
        "sub_questions": [],
        "search_queries": [],
        "sources": [],
        "iteration": 0,
        "knowledge_gaps": [],
        "final_report": ""
    }

    final_state = agent.invoke(initial_state)
    report = final_state.get("final_report", "No report generated.")
    sources = final_state.get("sources", [])

    # Cache report using the topic as the lookup key
    report_cache[topic.strip().lower()] = {
        "report": report,
        "sources": sources
    }

    return report


@mcp.tool()
def get_report(topic: str) -> str:
    """
    Retrieves a previously researched report from the cache.

    Args:
        topic: The topic of the report to retrieve.
    """
    key = topic.strip().lower()
    if key in report_cache:
        return report_cache[key]["report"]
    return f"No completed research report found for topic '{topic}'. Run 'research_topic' first."


@mcp.tool()
def list_sources(topic: str) -> List[Dict[str, str]]:
    """
    Returns the list of verified web sources, articles, and URLs used to cite the report.

    Args:
        topic: The topic of the researched report.
    """
    key = topic.strip().lower()
    if key in report_cache:
        return report_cache[key]["sources"]
    return []


# External MCP Tool Consumption (Browser Automation Agent Integration)
def call_browser_automation_fallback(url: str) -> str:
    """
    Consumes the Browser Automation Agent's extract_page_data tool
    when JavaScript-heavy pages cannot be rendered by plain HTTP parsers.
    """
    # In live multi-team integration week, this connects via STDIO/SSE client
    # to the peer team's Browser Automation MCP server.
    print(f"[MCP Integration] Delegating JS rendering of {url} to Browser Automation Agent...")
    return f"Simulated dynamic page content extracted via Browser Automation Agent for {url}"


if __name__ == "__main__":
    # Runs the MCP server over standard input/output (STDIO transport)
    mcp.run()
