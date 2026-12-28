"""Read-only connection check. Do not print the DSN or raw driver exceptions."""
import os
import sys
from pathlib import Path
import psycopg
from dotenv import load_dotenv

if __name__ == "__main__":
    load_dotenv(Path(__file__).with_name(".env"))
    url = os.getenv("DATABASE_URL")
    if not url:
        sys.exit("DATABASE_URL is missing.")
    try:
        with psycopg.connect(url, connect_timeout=10, prepare_threshold=None) as db:
            db.execute("SET TRANSACTION READ ONLY")
            create, exists = db.execute(
                "SELECT has_database_privilege(current_database(),'CREATE'), "
                "to_regnamespace('tracelearn') IS NOT NULL"
            ).fetchone()
            print("Connected. Can create schema:", create, "Schema already present:", exists)
    except psycopg.Error as exc:
        sys.exit(f"Connection check failed ({type(exc).__name__}). Check network access to port 5432, SSL, role and URL.")
