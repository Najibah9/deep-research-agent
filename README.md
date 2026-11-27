# 🔍 Deep Research & Report Agent

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-blue)](https://langchain-ai.github.io/langgraph/)
[![MCP](https://img.shields.io/badge/Protocol-MCP-orange)](https://modelcontextprotocol.io)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Frontend](https://img.shields.io/badge/Frontend-HTML5%20%2B%20Tailwind%20CSS-38BDF8)](https://tailwindcss.com)

An autonomous, spec-driven multi-agent research service built for the **RiSE Agentic AI Capstone (Project 1)**. Given a complex topic, the agent decomposes it into a structured research plan, conducts concurrent web investigations across parallel sub-agents, indexes findings into a per-report ChromaDB vector store, reflects on knowledge gaps, and synthesizes publication-ready Markdown reports with verifiable chunk-level citations.

---

## 🏗️ Architecture & Request Flow

```mermaid
flowchart TD
    User([User / Pure HTML5 + CSS Dashboard]) -->|HTTP REST| API[M4: FastAPI Service]
    PeerAgent([Peer Agent / Claude Desktop]) -->|STDIO / SSE| MCP[M5: FastMCP Server]
    
    API --> Graph[M3: LangGraph Engine]
    MCP --> Graph
    
    subgraph Core State Machine [LangGraph Workflow]
        Planner[Planner Node] -->|Sub-questions| Researcher[Researcher Workers]
        Researcher --> Writer[Writer Node]
        Writer --> Reflector{Reflection Check}
        Reflector -->|Gaps Found| Researcher
        Reflector -->|Complete| Formatter[Final Citation Formatter]
    end
    
    Researcher --> M1[M1: Search & Page Fetch]
    M1 --> M2[M2: Ingestion & Vector Index]
    M2 -->|Retrieved Chunks| Writer
```

---

## ⚡ 30-Minute Reusability Quickstart

Follow these exact steps to run the agent in under 10 minutes:

### Option A: Single-Command Docker Deployment (Recommended for Mentors)
```bash
# 1. Configure API keys in .env
cp .env.example .env

# 2. Build & launch container
docker compose up --build
```
* 🌐 **Vault 9 Web Dashboard:** **[http://localhost:8000](http://localhost:8000)**
* 📑 **Interactive Swagger API:** **[http://localhost:8000/docs](http://localhost:8000/docs)**
* 🩺 **Health Check:** **[http://localhost:8000/health](http://localhost:8000/health)**

---

### Option B: Local Python Setup

#### 1. Clone & Set Up Environment
```bash
git clone https://github.com/<org>/deep-research-agent.git
cd deep-research-agent

python -m venv venv
# Windows:
.\venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and configure your API keys:
```bash
cp .env.example .env
```
In `.env`:
```env
# Free web search key from https://app.tavily.com
TAVILY_API_KEY=tvly-your_key_here

# Free LLM key from https://console.groq.com/keys
GROQ_API_KEY=gsk_your_key_here
```

---

## 🚀 Running the Services

### Interface 1: Pure HTML5 + Tailwind Web Dashboard & FastAPI Backend
Start the single backend server:
```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```
* 🌐 **Interactive Web Dashboard:** Open **[http://localhost:8000](http://localhost:8000)** in any browser.  
  *(A pure HTML5/Tailwind/JS interface with real-time agent stage indicators, live stopwatch, suggestion chips, rendered Markdown with citations, copy to clipboard, and `.md` file download).*
* 📚 **Interactive Swagger API Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)
* 🟢 **Health Check:** `curl http://localhost:8000/health`

#### Example REST API Call:
```bash
# 1. Dispatch research job
curl -X POST "http://localhost:8000/research" \
     -H "Content-Type: application/json" \
     -d '{"topic": "Model Context Protocol architecture and benchmarks"}'

# Response:
# {"task_id": "b80a9b9d-a1fa-4de5-aaff-5c0bc0bd8d9c", "status": "queued", ...}

# 2. Poll for completed report
curl "http://localhost:8000/report/b80a9b9d-a1fa-4de5-aaff-5c0bc0bd8d9c"
```

---

### Interface 2: FastMCP Server (For Peer Agents & Claude Desktop)
Start the Model Context Protocol server:
```bash
python -m src.mcp_server.server
```
Or inspect with the official MCP Inspector:
```bash
npx @modelcontextprotocol/inspector python -m src.mcp_server.server
```

#### Exposed MCP Tools:
* `research_topic(topic: str)`: Dispatches the agent to research and return a cited report.
* `get_report(topic: str)`: Retrieves a previously generated report.
* `list_sources(topic: str)`: Lists verified citations and URLs used in the research.

---

### Deliverable 5: MCP Client Connector (Cross-Agent Interoperability)
Vault 9 consumes external tools from peer agents:
* **Browser Automation Fallback:** When encountering dynamic or JavaScript-heavy web pages (e.g. React/Vue SPAs) where static scraping yields insufficient text, `PageFetcher` automatically delegates extraction to the Browser Automation Agent's `extract_page_data` tool via MCP.
* **Fault-Tolerant Resilience:** If the peer agent is offline or encounters an error, the MCP client fails silently and preserves pipeline stability.

---

## 🧪 Running the Test Suite

Run unit and integration tests across all modules:
```bash
# Test Module 1 (Search & Fetch)
python test_m1.py

# Test Module 2 (Chunking & ChromaDB RAG)
python test_m2.py

# Test Module 4 (FastAPI REST API)
python test_m4_api.py

# Test Module 5 Server (FastMCP Registered Tools)
python test_m5_mcp.py

# Test Module 5 Client (Cross-Agent MCP Tool Fallback)
python test_m5_client.py

# Test Module 3 Agent (End-to-End LangGraph Multi-Agent Loop)
python test_agent.py

# Run Automated Benchmark Evaluation Suite (Deliverable 4)
python evals/run_evals.py --quick --use-cache
```
python test_m2.py

# Test Module 3 (LangGraph Multi-Agent Engine)
python test_agent.py

# Test Module 4 & Frontend Serving (FastAPI REST Endpoints + HTML UI)
python test_m4_api.py

# Test Module 5 (FastMCP Tools)
python test_m5_mcp.py
```

---

## 📦 Module Breakdown & Viva Reference

| Module | Component | File Path | Core Technology |
|---|---|---|---|
| **M1** | Search & Scraping | `src/tools/` | Tavily API, Trafilatura |
| **M2** | Ingestion & Vector Index | `src/rag/` | ChromaDB, LangChain Text Splitters |
| **M3** | LangGraph Agent Engine | `src/agent/` | LangGraph, Groq (`openai/gpt-oss-120b`) |
| **M4** | REST Application Service | `src/api/` | FastAPI, Pydantic v2, BackgroundTasks |
| **M5** | Reusable Tool Protocol | `src/mcp_server/` | FastMCP, Model Context Protocol |
| **M6** | Interactive Web UI | `ui/index.html` | Pure HTML5, Tailwind CSS, Lucide, Marked.js |

---

## ⚠️ Known Limits & Edge Cases
* **Client-side JavaScript Rendering:** Pages rendered entirely with client-side frameworks may yield minimal text from standard HTTP parsers; the agent gracefully falls back to peer Browser Automation tools.
* **Paywalled / CAPTCHA Content:** Paid or bot-protected sites are logged as unparseable and bypassed in favor of open academic and official web sources.
