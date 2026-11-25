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
