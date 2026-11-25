"""End-to-End Test for Module 3: Deep Research Agent LangGraph Execution."""
import time
from src.agent.graph import create_research_graph


def main():
    print("=" * 60)
    print("🚀 LAUNCHING DEEP RESEARCH & REPORT AGENT (LANGGRAPH)")
    print("=" * 60)

    # 1. Compile Graph
    agent = create_research_graph()

    # 2. Test Topic
    test_topic = "Model Context Protocol (MCP) in modern AI agents"
    print(f"\nUser Topic: '{test_topic}'\n")

    start_time = time.time()
    
    # 3. Execute LangGraph workflow
    initial_state = {
        "topic": test_topic,
        "sub_questions": [],
        "search_queries": [],
        "sources": [],
        "iteration": 0,
        "knowledge_gaps": [],
        "final_report": ""
    }

    final_state = agent.invoke(initial_state)
    elapsed = round(time.time() - start_time, 2)

    # 4. Results
    print("\n" + "=" * 60)
    print(f"🎉 RESEARCH COMPLETED IN {elapsed} SECONDS!")
    print("=" * 60)
    
    report = final_state.get("final_report", "No report generated.")
    
    # Save report to a file for easy viewing in VS Code
    with open("output_report.md", "w", encoding="utf-8") as f:
        f.write(report)

    print("\n--- REPORT PREVIEW (First 600 characters) ---\n")
    print(report[:600] + "\n...")
    print("\n📄 Full report saved to: output_report.md")
    print("💡 Open 'output_report.md' in VS Code and press 'Ctrl + Shift + V' to view it formatted!")


if __name__ == "__main__":
    main()
