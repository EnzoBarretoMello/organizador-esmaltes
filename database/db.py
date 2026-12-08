
import sqlite3
from pathlib import Path
from contextlib import closing

ROOT = Path(__file__).resolve().parents[1]

DB_PATH = ROOT / "database" / "esmaltes.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(
        DB_PATH,
        check_same_thread=False
    )

    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db():
    schema_path = ROOT / "database" / "schema.sql"

    with closing(get_connection()) as conn:
        with conn:
            schema = schema_path.read_text(encoding="utf-8")
            conn.executescript(schema)


def fetch_all(query, params=()):
    with closing(get_connection()) as conn:
        return conn.execute(query, params).fetchall()


def execute(query, params=()):
    with closing(get_connection()) as conn:
        with conn:
            cursor = conn.execute(query, params)
            return cursor.lastrowid
