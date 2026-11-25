"""Module 4 (M4): FastAPI Application Service exposing asynchronous REST endpoints and Web UI."""
import os
import uuid
import time
from typing import Dict, Any, List
from fastapi import FastAPI, BackgroundTasks, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse

from src.api.schemas import (
    ResearchRequest,
    ResearchSubmitResponse,
    ReportResultResponse,
    HealthResponse
)
from src.agent.graph import create_research_graph


app = FastAPI(
    title="Vault 9 — Deep Research Agent API",
    version="1.0.0",
    description="Autonomous multi-agent research service powered by LangGraph, FastAPI, and MCP."
)

# Enable CORS for frontend and external consumers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory task repository (tracks background runs)
tasks_db: Dict[str, Dict[str, Any]] = {}


def run_agent_in_background(task_id: str, topic: str):
    """Executes the LangGraph research workflow in a background thread with streaming telemetry."""
    start_time = time.time()
    try:
        tasks_db[task_id]["status"] = "running"
        tasks_db[task_id]["current_step"] = "planner"
        tasks_db[task_id]["step_message"] = "Planner Agent: Decomposing topic into targeted sub-questions..."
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

        state = dict(initial_state)
        for event in agent.stream(initial_state):
            for node_name, state_update in event.items():
                state.update(state_update)
                tasks_db[task_id]["current_step"] = node_name

                if node_name == "planner":
                    sub_qs = state.get("sub_questions", [])
                    tasks_db[task_id]["sub_questions"] = sub_qs
                    tasks_db[task_id]["step_message"] = f"Decomposed into {len(sub_qs)} sub-questions. Deploying parallel web search..."
                    print(f"\n[Vault 9] Planner generated {len(sub_qs)} sub-questions: {sub_qs}")

                elif node_name == "researcher":
                    srcs = state.get("sources", [])
                    tasks_db[task_id]["sources"] = srcs
                    tasks_db[task_id]["step_message"] = f"Parallel search & scraping completed ({len(srcs)} sources indexed in ChromaDB)."

                elif node_name == "writer":
                    tasks_db[task_id]["step_message"] = "Writer Agent: Synthesizing comprehensive briefing with citations..."

                elif node_name == "reflector":
                    gaps = state.get("knowledge_gaps", [])
                    if gaps:
                        tasks_db[task_id]["step_message"] = f"Reflection Agent: Found {len(gaps)} knowledge gaps. Triggering follow-up crawl..."
                    else:
                        tasks_db[task_id]["step_message"] = "Reflection Agent: All inquiry dimensions verified."

        elapsed = round(time.time() - start_time, 2)

        tasks_db[task_id].update({
            "status": "completed",
            "current_step": "completed",
            "step_message": "Research briefing compiled and verified.",
            "sub_questions": state.get("sub_questions", []),
            "final_report": state.get("final_report", ""),
            "sources": state.get("sources", []),
            "elapsed_seconds": elapsed,
            "error": None
        })
        print(f"\n[Vault 9] Task {task_id} completed successfully in {elapsed}s.")

    except Exception as e:
        print(f"\n[Vault 9] Task {task_id} failed: {e}")
        tasks_db[task_id].update({
            "status": "failed",
            "error": str(e)
        })


@app.get("/", response_class=FileResponse, tags=["UI"])
def serve_frontend_ui():
    """Serves the Vault 9 black glass web dashboard."""
    possible_paths = [
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "ui", "index.html")),
        r"C:\deep-research-agent\ui\index.html"
    ]
    for p in possible_paths:
        if os.path.exists(p):
            return FileResponse(p)
    return HTMLResponse("<h1>Vault 9 API</h1><p>Visit <a href='/docs'>/docs</a></p>")


@app.get("/cat.png", tags=["UI"])
def serve_cat_logo():
    """Serves the pixel cat logo image."""
    possible_paths = [
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "ui", "cat.png")),
        r"C:\deep-research-agent\ui\cat.png"
    ]
    for p in possible_paths:
        if os.path.exists(p):
            return FileResponse(p, media_type="image/png")
    raise HTTPException(status_code=404, detail="Cat icon not found.")


@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check():
    """Health check endpoint required by the RiSE capstone evaluation."""
    return HealthResponse(status="ok", service="vault-9-agent", version="1.0.0")


@app.post(
    "/research",
    response_model=ResearchSubmitResponse,
    status_code=status.HTTP_202_ACCEPTED,
    tags=["Research"]
)
def submit_research_topic(
    request: ResearchRequest,
    background_tasks: BackgroundTasks
):
    """
    Submits a research topic to be processed by the LangGraph agent in the background.
    Returns immediately with a task_id for non-blocking polling.
    """
    task_id = str(uuid.uuid4())
    tasks_db[task_id] = {
        "task_id": task_id,
        "topic": request.topic,
        "status": "queued",
        "sub_questions": [],
        "current_step": "initializing",
        "step_message": "Queued in Vault 9 dispatcher...",
        "final_report": None,
        "sources": [],
        "elapsed_seconds": None,
        "error": None
    }

    # Dispatch to background task worker
    background_tasks.add_task(run_agent_in_background, task_id, request.topic)

    return ResearchSubmitResponse(
        task_id=task_id,
        status="queued",
        message="Research agent dispatched. Check status at /report/{task_id}."
    )


@app.get(
    "/report/{task_id}",
    response_model=ReportResultResponse,
    tags=["Research"]
)
def get_research_report(task_id: str):
    """
    Retrieves the status, citations, and completed Markdown report for a given task_id.
    """
    if task_id not in tasks_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task ID '{task_id}' not found."
        )

    task_data = tasks_db[task_id]
    return ReportResultResponse(
        task_id=task_id,
        status=task_data["status"],
        topic=task_data["topic"],
        sub_questions=task_data.get("sub_questions", []),
        current_step=task_data.get("current_step"),
        step_message=task_data.get("step_message"),
        final_report=task_data.get("final_report"),
        sources=task_data.get("sources", []),
        elapsed_seconds=task_data.get("elapsed_seconds"),
        error=task_data.get("error")
    )


@app.get("/reports", tags=["Research"])
def list_all_reports():
    """Lists summary of all generated research reports."""
    summary = []
    for tid, data in tasks_db.items():
        summary.append({
            "task_id": tid,
            "topic": data["topic"],
            "status": data["status"],
            "elapsed_seconds": data["elapsed_seconds"],
            "sources_count": len(data["sources"])
        })
    return summary
