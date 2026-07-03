"""Application configuration.

Loads settings from the .env file and configures logging.
Generated SQL is written to app.log (not the terminal) unless
SHOW_SQL=true is set in .env.
"""

import logging
import os

from dotenv import load_dotenv

load_dotenv()

# --- Database settings ---
DB_DIALECT = os.getenv("DB_DIALECT", "mysql")  # "mysql" or "postgresql"
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "ai_agent_db")

_DRIVERS = {
    "mysql": "mysql+pymysql",
    "postgresql": "postgresql+psycopg2",
}

if DB_DIALECT not in _DRIVERS:
    raise ValueError(
        f"Unsupported DB_DIALECT '{DB_DIALECT}'. Use 'mysql' or 'postgresql'."
    )

DATABASE_URL = (
    f"{_DRIVERS[DB_DIALECT]}://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# --- LLM settings ---
LLM_MODEL = os.getenv("LLM_MODEL", "llama3")

# --- Behaviour settings ---
# Show the generated SQL in the terminal (useful for demos/debugging).
SHOW_SQL = os.getenv("SHOW_SQL", "false").lower() == "true"

# --- Logging ---
# Every generated query and execution result is audited in app.log,
# so nothing is lost even when SHOW_SQL is off.
logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger("ai_sql_agent")
