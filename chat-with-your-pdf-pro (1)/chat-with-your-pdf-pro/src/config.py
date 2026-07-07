"""
Central configuration for Chat-With-Your-PDF Pro.

Author: Bhanu Jai Chandu (https://github.com/Lathajaichandu)
"""
import os
from dotenv import load_dotenv

load_dotenv()

# --- LLM settings ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

# --- Embedding / retrieval settings ---
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 800))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 120))
TOP_K = int(os.getenv("TOP_K", 4))

# --- Paths ---
VECTOR_STORE_DIR = os.getenv("VECTOR_STORE_DIR", "vector_stores")
AUTH_CONFIG_PATH = os.getenv("AUTH_CONFIG_PATH", "config/auth_config.yaml")

# --- App metadata ---
APP_TITLE = "📄 Chat With Your PDF — Pro"
APP_AUTHOR = "Bhanu Jai Chandu"
