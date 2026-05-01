import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).parent.parent

# Paths
DATA_DIR = ROOT / "data"
SUPPORT_TICKETS_DIR = ROOT / "support_tickets"
OUTPUT_CSV = ROOT / "output.csv"
LOG_FILE = ROOT / "log.txt"
CHROMA_DIR = ROOT / "chroma_db"

# NVIDIA Build API
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")
NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
MODEL_NAME = os.getenv("NVIDIA_MODEL", "meta/llama-3.3-70b-instruct")
MAX_TOKENS = 1024
TEMPERATURE = 0.1

# RAG
EMBED_MODEL = "all-MiniLM-L6-v2"
TOP_K = 5
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# Domains — must match corpus subdirectory names exactly
DOMAINS = ["hackerrank", "claude", "visa"]

# Output column names — DO NOT change these, they must match expected output
OUTPUT_COLUMNS = ["ticket_id", "status", "product_area", "response", "justification", "request_type"]

# Valid status values
STATUS_REPLY = "Replied"
STATUS_ESCALATE = "Escalated"
