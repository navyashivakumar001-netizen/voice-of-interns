import sqlite3
from database.db import initialize_database, get_connection
from database.migration import run_migrations

print("Initializing database...")
initialize_database()

with get_connection() as conn:
    run_migrations(conn)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in cursor.fetchall()]
    print("Database Tables in SQLite:", sorted(tables))

print("Phase 1 Migration Test Completed Successfully!")
