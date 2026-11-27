import os
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# High-performance model active on your Groq key
DEFAULT_MODEL = "openai/gpt-oss-120b"

# Chunking settings for RAG
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

# Peer Agent MCP Integration (Deliverable 5)
BROWSER_AGENT_MCP_URL = os.getenv("BROWSER_AGENT_MCP_URL", "http://localhost:8001/sse")
BROWSER_AGENT_ENABLED = os.getenv("BROWSER_AGENT_ENABLED", "true").lower() in ("true", "1", "yes")
