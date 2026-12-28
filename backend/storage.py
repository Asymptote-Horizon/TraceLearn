"""Shared workspace store. A disposable FOLIO_DB always isolates test runs."""
import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).resolve().parent

def database():
    if os.getenv("FOLIO_DB"):
        return "sqlite"
    return "postgres" if os.getenv("DATABASE_URL") else "sqlite"

class Postgres:
    def __init__(self, conn):
        self.conn = conn

    def execute(self, sql, args=()):
        # Only fixed internal statements use this placeholder conversion.
        return self.conn.execute(sql.replace("?", "%s"), args)

@contextmanager
def transaction():
    pg = database() == "postgres"
    if os.getenv("TRACELEARN_HOSTED") == "1":
        if not pg or not all(os.getenv("TRACELEARN_"+role+"_PASSWORD","").strip()
                             for role in ("STUDENT","FACULTY")):
            raise RuntimeError("Hosted demo needs DATABASE_URL and both profile passwords.")
        if os.environ["TRACELEARN_STUDENT_PASSWORD"] == os.environ["TRACELEARN_FACULTY_PASSWORD"]:
            raise RuntimeError("Use different profile passwords.")
    if pg:
        import psycopg
        raw = psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=12, prepare_threshold=None)
    else:
        raw = sqlite3.connect(os.getenv("FOLIO_DB", str(HERE / "tracelearn.sqlite3")),timeout=15)
    try:
        with raw:
            conn = Postgres(raw) if pg else raw
            if pg:
                conn.execute("SET LOCAL lock_timeout = '10s'")
                conn.execute("SELECT pg_advisory_xact_lock(715300223)")
                conn.execute("CREATE SCHEMA IF NOT EXISTS tracelearn")
                conn.execute("SET LOCAL search_path TO tracelearn")
            else:
                conn.execute("BEGIN IMMEDIATE")
            conn.execute("CREATE TABLE IF NOT EXISTS workspace (id INTEGER PRIMARY KEY, version INTEGER, data TEXT)")
            conn.execute("CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, role TEXT, expires DOUBLE PRECISION)")
            row = conn.execute("SELECT version,data FROM workspace WHERE id=1").fetchone()
            if not row:
                seed = (HERE / "seed.json").read_text(encoding="utf8")
                conn.execute("INSERT INTO workspace VALUES (1,0,?)", (seed,))
                row = (0, seed)
            yield conn, row[0], json.loads(row[1])
    finally:
        raw.close()
