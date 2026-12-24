import os
from pathlib import Path
from langchain_ollama import ChatOllama
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")

if not os.getenv("NVIDIA_API_KEY"):
    raise ValueError("NVIDIA_API_KEY not found in .env file")

if not os.getenv("OLLAMA_BASE_URL"):
    raise ValueError("OLLAMA_BASE_URL not found in .env file")

api_key = os.getenv("NVIDIA_API_KEY")
ollama_base_url = os.getenv("OLLAMA_BASE_URL")

llm = ChatNVIDIA(
    model="nvidia/nemotron-3.5-lightning-30b-a3b",
    api_key=api_key,
    temperature=0,
    top_p=0.95,
    max_tokens=16384,
)

llm_local = ChatOllama(
    model="qwen3.5:9b",
    temperature=0,
    base_url=ollama_base_url,
    timeout=45,
    max_retries=4,
)
