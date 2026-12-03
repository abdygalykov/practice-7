"""Database helpers (SQLite). All paths are absolute so cron works."""
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "batch.db"
MODEL_PATH = BASE_DIR / "models" / "model.joblib"

FEATURES = ["sepal_length", "sepal_width", "petal_length", "petal_width"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS input_data (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    sepal_length REAL NOT NULL,
    sepal_width  REAL NOT NULL,
    petal_length REAL NOT NULL,
    petal_width  REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS predictions (
    id                   INTEGER PRIMARY KEY,
    prediction           TEXT NOT NULL,
    prediction_timestamp TEXT NOT NULL,
    FOREIGN KEY (id) REFERENCES input_data(id)
);
"""


def get_conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(SCHEMA)
