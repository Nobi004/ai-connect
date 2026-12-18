"""Settings read from environment variables."""

import os
from pathlib import Path

# Root of the server project (parent of this formdesk package).
SERVER_ROOT = Path(__file__).resolve().parent.parent

FORMS_DIR = Path(os.environ.get("FORMDESK_FORMS_DIR", SERVER_ROOT / "forms"))
INDEX_PATH = Path(os.environ.get("FORMDESK_INDEX_PATH", FORMS_DIR / "index.json"))
DB_PATH = Path(os.environ.get("FORMDESK_DB_PATH", SERVER_ROOT / "formdesk.db"))
MCP_PATH = os.environ.get("FORMDESK_MCP_PATH", "/api/mcp")
RATE_LIMIT_PER_MIN = int(os.environ.get("FORMDESK_RATE_LIMIT_PER_MIN", "60"))
ALLOWED_HOSTS = [h for h in os.environ.get("FORMDESK_ALLOWED_HOSTS", "").split(",") if h]
PROGRESS_EVERY_SECONDS = float(os.environ.get("FORMDESK_PROGRESS_EVERY_SECONDS", "15"))
