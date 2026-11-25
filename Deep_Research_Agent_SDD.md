# Software Specification Document (SDD)
## Project: Deep Research & Report Agent (RiSE Capstone Project 1)

---

### Document Control
- **Document Version:** 1.0.0
- **Status:** Ready for Mentor Sign-Off
- **Date:** November 19, 2026
- **Author:** RiSE Capstone Project 1 Team
- **Project Repository:** `https://github.com/<org>/deep-research-agent`

---

## 1. Executive Summary & Problem Statement

### 1.1 Problem Statement
Conducting deep research on complex topics—such as emerging technologies, market landscapes, or competitive intelligence—demands hours of repetitive manual labor: querying multiple search engines, opening dozens of tabs, parsing paywalled or unstructured pages, consolidating notes, cross-checking facts, and formatting citations. Current single-turn LLMs hallucinate sources, fail to browse comprehensively, and cannot execute iterative, multi-step investigation loops.

### 1.2 Proposed Solution
The **Deep Research & Report Agent** is an autonomous, reusable agentic system built with LangGraph, FastAPI, and Model Context Protocol (MCP). Given a research topic, the agent:
1. Deconstructs the topic into a structured, editable research plan.
2. Spawns parallel sub-agents to search the web and parse authoritative sources.
3. Indexes retrieved data into a per-report vector store.
4. Executes an automated reflection loop to uncover knowledge gaps and launch targeted follow-up queries.
5. Synthesizes a structured, publication-ready Markdown report with inline citations strictly grounded in verified source chunks.
6. Exposes both a REST API (FastAPI) and an MCP server for cross-agent consumption.

---

## 2. Target Users & Personas

| Persona | Role | Primary Need | Value Delivered |
|---|---|---|---|
| **Tech Scout / Engineer** | Enterprise R&D | Deep technical literature and architecture reviews. | Synthesizes technical docs, GitHub repos, and whitepapers into cited briefings. |
| **Market / Sales Analyst** | GTM Team | Competitor analysis, pricing comparisons, and industry trends. | Delivers rapid market intelligence reports with verifiable references. |
| **RiSE Peer Agent (Data Analyst)**| Autonomous Agent | Contextual external data and industry benchmarks via MCP. | Programmatically queries `research_topic` tool via MCP protocol without human intervention. |

---

## 3. Scope of Work

### 3.1 In-Scope: Compulsory Requirements
- **Interactive Research Planner:** Automatically breaks the input topic into 3–7 sub-questions; presents the plan to the user for interactive editing before execution starts.
- **Search & Ingestion Pipeline:** Web searching via Tavily API / SearXNG and page extraction using Trafilatura / Jina Reader.
- **Parallel Sub-Agent Execution:** LangGraph Map-Reduce graph executing concurrent researchers per approved sub-question.
- **Per-Report Vector Store (RAG):** In-memory or local persistent vector index (ChromaDB / Qdrant) chunking fetched pages to prevent hallucinated references.
- **Iterative Reflection Loop:** Evaluator node that reviews gathered findings, identifies missing perspectives or weak citations, and executes targeted secondary searches.
- **Cited Markdown Report Generation:** Comprehensive report with clear section headings, claim-to-chunk inline citations (`[^1]`), and an aggregated bibliography list.
- **Dual Reusable Interfaces:**
  - REST API with FastAPI (`POST /research`, `GET /report/{id}`, `GET /health`).
  - MCP Server exposing `research_topic`, `get_report`, and `list_sources`.
- **MCP Consumption:** Consumes the Browser Automation Agent’s `extract_page_data` tool when JavaScript-heavy web pages cannot be scraped by plain HTTP parsers.
- **Separated Frontend:** Streamlit UI communicating exclusively via FastAPI REST endpoints (no agent or database logic in UI).
- **Observability:** Langfuse integration capturing run traces, sub-agent steps, token consumption, and cost.

### 3.2 In-Scope: Additional & Bonus Features
- **Depth Configuration:** Configurable modes (`Quick`: 1–2 iterations, `Standard`: 3–5 iterations, `Deep`: comprehensive recursion).
- **Multi-Format Export:** Export final report to DOCX and PDF.
- **File Upload as Sources:** Allow uploading local reference PDFs to augment web queries.
- **Cost & Latency Budgeting:** Per-run maximum token, search query, and runtime limits.
- **Source Credibility Scoring:** Heuristic ranking of domains (.edu, .gov, peer-reviewed, official docs vs unverified blogs).

### 3.3 Out-of-Scope (Explicit Boundaries)
- Direct user database mutations or executing unauthorized client-side JavaScript.
- Bypassing paywalls, login walls, or CAPTCHA-protected services.
- Real-time conversational multi-user collaboration in a single active session (reports are generated per session ID).
- Native mobile application clients.

---

## 4. User Stories & Acceptance Criteria

### US-1: Research Plan Formulation & Editing
> **As an** Analyst,  
> **I want to** review and modify the agent's proposed research sub-questions before execution,  
> **So that** the agent focuses strictly on the aspects I care about.

- **AC 1.1:** When a user submits a prompt (e.g., *"Quantum Computing advances in 2026"*), the agent returns a plan with 3–6 distinct sub-questions within 10 seconds.
- **AC 1.2:** The user can add new sub-questions, remove existing ones, or edit the text in the UI/API before approving execution.
- **AC 1.3:** If the user approves without edits, the system immediately dispatches the researcher graph.

### US-2: Parallel Deep Searching & Scraping
> **As a** Researcher,  
> **I want the** agent to investigate multiple sub-topics in parallel,  
> **So that** research time is minimized and broad coverage is achieved.

- **AC 2.1:** Each approved sub-question is assigned to an isolated LangGraph worker executing in parallel.
- **AC 2.2:** Each worker executes web searches, scrapes raw web pages, strips boilerplate (ads, navbars) via Trafilatura, and falls back to Jina Reader or Browser Automation MCP if blocked by client-side JS rendering.
- **AC 2.3:** Network timeouts or HTTP 404/403 errors on single URLs do not terminate the run; the agent logs the failure and attempts fallback URLs.

### US-3: Grounded Report Generation with In-line Citations
> **As a** Stakeholder,  
> **I want** every substantive claim in the final report to reference an exact scraped source chunk,  
> **So that** I can verify facts and be certain the agent is not hallucinating.

- **AC 3.1:** All claims in the generated Markdown report must include an inline anchor (e.g., `[1]`, `[2]`).
- **AC 3.2:** Every anchor must resolve to a valid URL and text snippet in the terminal "References" section.
- **AC 3.3:** Citation accuracy on benchmark eval tests must achieve $\ge 90\%$ semantic grounding against retrieved text chunks.

### US-4: Reflection & Gap Analysis
> **As a** Quality Reviewer,  
> **I want the** agent to critically evaluate its own draft,  
> **So that** omitted perspectives, ambiguous statements, or missing numbers are researched before final output.

- **AC 4.1:** After initial draft compilation, a Reflection node identifies up to 3 knowledge gaps.
- **AC 4.2:** If gaps exceed confidence threshold $\tau = 0.7$, the agent automatically triggers supplementary search queries.
- **AC 4.3:** The reflection loop executes at most $N$ times (configured by the depth setting; default $N=1$ for standard mode) to prevent runaway costs.

### US-5: Reusable MCP Server Integration
> **As a** Peer Capstone Agent (e.g., Data Analyst Agent),  
> **I want to** invoke the research agent via Model Context Protocol tools,  
> **So that** I can incorporate external industry context into my analysis.

- **AC 5.1:** The agent exposes a standalone FastMCP server implementing `research_topic`, `get_report`, and `list_sources`.
- **AC 5.2:** The tools must pass verification in the standard MCP Inspector and Claude Desktop.
- **AC 5.3:** The agent successfully consumes the Browser Automation Agent’s `extract_page_data` tool when encountering JavaScript-only pages.

---

## 5. Technical Requirements & Reusability Standards

| Category | Requirement | Specification |
|---|---|---|
| **Language & Core** | Python 3.11+ | Strict typing with Pydantic v2 schemas |
| **Agent Framework** | LangGraph | Map-reduce graph state machine with checkpointing |
| **API Backend** | FastAPI | OpenAPI documentation at `/docs`, async non-blocking endpoints |
| **Tool Protocol** | FastMCP / MCP SDK | STDIO and SSE/Stream transport compliant |
| **Vector Index** | ChromaDB / Qdrant | In-memory or local embedded storage per report |
| **Observability** | Langfuse | Tracing on all LLM calls, tool executions, and latency metrics |
| **Containerization**| Docker & Compose | Single command startup: `docker compose up` |
| **Reusability** | 30-Minute Standard | External teams can spin up and call the agent via README in $<30$ min |

---

## 6. Modular Architecture & Team Ownership

According to the RiSE rubric, every team member must own 1–2 distinct modules and demonstrate end-to-end request tracing during evaluation.

```mermaid
flowchart TD
    User([User / Streamlit UI]) -->|HTTP REST| M4[M4: FastAPI Service]
    PeerAgent([Peer Agent / MCP Host]) -->|MCP Protocol| M5[M5: FastMCP Server]
    
    M4 --> M3[M3: LangGraph Orchestrator]
    M5 --> M3
    
    subgraph Core Agent [M3: LangGraph State Machine]
        Planner[Planner Node] -->|Map Sub-questions| Researcher[Parallel Researcher Nodes]
        Researcher --> Writer[Writer Node]
        Writer --> Reflector{Reflection & Gap Check}
        Reflector -->|Gaps Found| Researcher
        Reflector -->|Complete| Formatter[Final Citation Formatter]
    end
    
    Researcher --> M1[M1: Search & Page Fetch Tools]
    M1 -->|Fallback for JS| ExtAgent[External Browser Automation MCP]
    
    M1 --> M2[M2: Ingestion & Vector Index]
    M2 -->|Retrieved Chunks| Writer
```

### Module Responsibilities:
- **M1: Search & Page-Fetch Tools:** Integrates Tavily / SearXNG, Trafilatura HTML parsing, rate limiting, and fallback handling.
- **M2: Ingestion & Vector Index:** Document chunking, embedding generation, ChromaDB/Qdrant storage, and similarity retrieval.
- **M3: LangGraph Engine:** State definition, planner node, parallel fan-out sub-agents, writer synthesis, and reflection loop.
- **M4: FastAPI Service:** REST routes (`/research`, `/report/{id}`, `/health`), background task workers, and Pydantic validation.
- **M5: MCP Server & Client:** FastMCP server exposing 3 tools and client connector consuming Browser Automation tools.
- **M6: Streamlit UI:** User interface for topic input, interactive plan modification, live progress streaming, and Markdown rendering.

---

## 7. Success Metrics & Quality Targets

1. **Citation Grounding:** $\ge 90\%$ of report claims directly supported by retrieved chunks.
2. **Hallucination Rate:** $< 5\%$ unsupported assertions on benchmark test questions.
3. **Execution Latency:**
   - Quick Mode: $< 60$ seconds.
   - Standard Mode: $< 3$ minutes.
4. **Resilience:** $100\%$ graceful handling of dead links, rate limits, and network dropouts without worker crashes.
5. **Reusability Benchmark:** Another team can execute an end-to-end query using only the README in $<30$ minutes.
6. **Test Coverage:** $\ge 70\%$ unit test coverage across M1–M5 core modules.

---

## 8. Mentor Sign-Off & Approvals

| Role | Name | Signature / Status | Date |
|---|---|---|---|
| **Student Lead** | [Your Name] | Pending Submission | Nov 19, 2026 |
| **Team Member (M1-M2)**| [Member 2] | Reviewed | Nov 19, 2026 |
| **Team Member (M3-M4)**| [Member 3] | Reviewed | Nov 19, 2026 |
| **Team Member (M5-M6)**| [Member 4] | Reviewed | Nov 19, 2026 |
| **Faculty / RiSE Mentor**| [Mentor Name] | **[PENDING SIGN-OFF]** | -- |
