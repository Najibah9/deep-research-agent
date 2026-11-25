"""Unit Test for ReportEvaluator."""
import os
import json
from evals.evaluator import ReportEvaluator


def test_evaluator():
    print("=" * 60)
    print("🧪 TESTING REPORTEVALUATOR ON VAULT 9 BENCHMARK REPORT")
    print("=" * 60)

    # 1. Load benchmark dataset
    with open("evals/benchmarks.json", "r", encoding="utf-8") as f:
        benchmarks = json.load(f)
    assert len(benchmarks) == 25, f"Expected 25 benchmarks, found {len(benchmarks)}"
    print(f"1. Verified Benchmark Dataset: Loaded {len(benchmarks)} curated tasks across 5 domains.")

    # 2. Test Planning Evaluation
    sample_sub_qs = [
        "What are the core architecture components of Model Context Protocol?",
        "What security vulnerabilities exist in MCP tool-calling pipelines?",
        "How does MCP compare with OpenAI Assistants API in production?"
    ]
    planning_eval = ReportEvaluator.evaluate_planning(sample_sub_qs)
    assert planning_eval["score"] == 1.0, f"Expected 1.0, got {planning_eval['score']}"
    print(f"2. Planning Evaluation: Score {planning_eval['score']} (3 non-trivial sub-questions).")

    # 3. Test on output_report.md
    if os.path.exists("output_report.md"):
        with open("output_report.md", "r", encoding="utf-8") as f:
            report_text = f.read()

        # The real verified sources scraped by the agent in test_agent.py
        sample_sources = [
            {"title": "Advancing Multi-Agent Systems Through Model Context Protocol", "url": "https://arxiv.org/html/2504.21030v1"},
            {"title": "Securing the Model Context Protocol (MCP): Risks, Controls, and Governance", "url": "https://arxiv.org/html/2511.20920v1"},
            {"title": "MCP vs OpenAI Function Calling vs LangChain", "url": "https://docs.gostoa.dev/blog/mcp-vs-openai-function-calling-vs-langchain"},
            {"title": "Advancing Multi-Agent Systems Through MCP", "url": "https://medium.com/@EleventhHourEnthusiast/advancing-multi-agent-systems-through-model-context-protocol-architecture-implementation-and-5146564bc1ff"}
        ]

        eval_res = ReportEvaluator.evaluate_full_report(
            topic="Model Context Protocol (MCP) in modern AI agents",
            sub_questions=sample_sub_qs,
            final_report=report_text,
            sources=sample_sources,
            elapsed_seconds=32.4
        )

        print("\n3. Full Evaluation Metrics on output_report.md:")
        print(f"   • Composite Quality Score: {eval_res['composite_score']}%")
        print(f"   • Citation Grounding:      {eval_res['grounding']['score'] * 100}% (Target >= 90%)")
        print(f"   • Hallucination Rate:      {eval_res['hallucination']['rate'] * 100}% (Target < 5%)")
        print(f"   • Structural Completeness: {eval_res['completeness']['score'] * 100}%")
        print(f"   • Overall Status:          {eval_res['status']}")

        assert eval_res["grounding"]["score"] >= 0.90, "Grounding should be >= 0.90"
        assert eval_res["hallucination"]["rate"] <= 0.05, "Hallucination rate should be <= 0.05"
        assert eval_res["status"] == "PASSED"
        print("\n✅ All success criteria passed successfully!")

    print("=" * 60)
    print("🎉 REPORTEVALUATOR UNIT TEST COMPLETED!")
    print("=" * 60)


if __name__ == "__main__":
    test_evaluator()
