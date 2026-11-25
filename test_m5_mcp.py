"""Module 5 (M5) Verification Test for FastMCP Server Tools."""
import asyncio
from src.mcp_server.server import mcp, report_cache


def test_mcp_tools_registration():
    print("1. Inspecting FastMCP Registered Tools...")
    # FastMCP stores tools in its internal registry
    # Check if tools are registered
    tool_names = [tool.name for tool in asyncio.run(mcp.list_tools())]
    print(f"   Registered Tools: {tool_names}")
    
    assert "research_topic" in tool_names, "Missing 'research_topic' tool!"
    assert "get_report" in tool_names, "Missing 'get_report' tool!"
    assert "list_sources" in tool_names, "Missing 'list_sources' tool!"
    print("   ✅ All 3 compulsory MCP tools are registered with FastMCP!")


def test_mcp_cache_functions():
    print("\n2. Testing get_report and list_sources cache logic...")
    test_topic = "Quantum Computing in 2026"
    test_key = test_topic.strip().lower()
    
    # Pre-populate cache
    report_cache[test_key] = {
        "report": "# Quantum Computing 2026\n\nProgress overview [^1].",
        "sources": [{"url": "https://ibm.com/quantum", "title": "IBM Quantum Roadmap"}]
    }

    # Test get_report tool
    from src.mcp_server.server import get_report, list_sources
    fetched_report = get_report(test_topic)
    assert "# Quantum Computing 2026" in fetched_report
    print("   ✅ 'get_report' tool returned cached Markdown report.")

    # Test list_sources tool
    fetched_sources = list_sources(test_topic)
    assert len(fetched_sources) == 1
    assert fetched_sources[0]["url"] == "https://ibm.com/quantum"
    print("   ✅ 'list_sources' tool returned verified source list.")


def main():
    print("=" * 60)
    print("🧪 TESTING MODULE 5: FASTMCP SERVER SPECIFICATION")
    print("=" * 60)
    test_mcp_tools_registration()
    test_mcp_cache_functions()
    print("\n" + "=" * 60)
    print("🎉 ALL FASTMCP SERVER TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    main()
