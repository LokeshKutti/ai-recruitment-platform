"""All settings come from environment variables (or backend/.env)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_env_file():
    env_file = BASE_DIR / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"'))


_load_env_file()


def get(name, default=""):
    return os.environ.get(name) or default


DATABASE_URL = get("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/recruitment")
# Hosting services give "postgresql://..."; tell SQLAlchemy to use the psycopg driver.
for prefix in ("postgres://", "postgresql://"):
    if DATABASE_URL.startswith(prefix):
        DATABASE_URL = "postgresql+psycopg://" + DATABASE_URL[len(prefix):]
HR_USERNAME = get("HR_USERNAME", "hr")
HR_PASSWORD = get("HR_PASSWORD", "hr-demo-123")
SECRET_KEY = get("SECRET_KEY", "local-development-only")
FRONTEND_ORIGIN = get("FRONTEND_ORIGIN", "http://localhost:5173")

AI_PROVIDER = get("AI_PROVIDER", "auto")  # auto | gemini | claude | offline
GEMINI_API_KEY = get("GEMINI_API_KEY")
GEMINI_MODEL = get("GEMINI_MODEL", "gemini-3.8-flash")
GEMINI_FALLBACK_MODEL = get("GEMINI_FALLBACK_MODEL", "gemini-3.5-flash-lite")  # used when busy
ANTHROPIC_API_KEY = get("ANTHROPIC_API_KEY")
CLAUDE_MODEL = get("CLAUDE_MODEL", "claude-opus-5-6")


def check_production_secrets():
    """A public server must not run with the passwords written in this repository."""
    if get("RENDER") and (HR_PASSWORD == "hr-demo-123" or SECRET_KEY in
                          ("local-development-only", "change-this-to-any-long-random-text")):
        raise RuntimeError("Set your own HR_PASSWORD and SECRET_KEY before deploying")
