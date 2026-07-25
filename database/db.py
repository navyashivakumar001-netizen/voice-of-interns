"""
Voice of Interns™ — Database Connection Management
"""
import sqlite3
import logging
from pathlib import Path
from typing import Optional

from config.settings import DB_PATH

logger = logging.getLogger("voi.database")

def get_database_path() -> Path:
    """Return the configured database path."""
    return DB_PATH

def database_exists() -> bool:
    """Check if the SQLite database file exists."""
    return get_database_path().exists()

def get_connection(db_path: Optional[Path] = None) -> sqlite3.Connection:
    """
    Get a configured SQLite database connection.
    
    Creates parent directories if they don't exist.
    Enables foreign keys and uses sqlite3.Row for rows.
    """
    path = db_path if db_path is not None else get_database_path()
    
    # Ensure parent directory exists
    path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        conn = sqlite3.connect(str(path))
        conn.row_factory = sqlite3.Row
        # Enable foreign key support
        conn.execute("PRAGMA foreign_keys = ON")
        return conn
    except sqlite3.Error as e:
        logger.error(f"Failed to connect to database at {path}: {e}")
        raise

from database.migration import run_migrations

def initialize_database(db_path: Optional[Path] = None) -> None:
    """
    Initialize the database using schema.sql and apply V2 migrations.
    Idempotent operation (uses IF NOT EXISTS).
    """
    path = db_path if db_path is not None else get_database_path()
    
    # Locate schema.sql relative to this file
    schema_path = Path(__file__).parent / "schema.sql"
    
    if not schema_path.exists():
        msg = f"Schema file not found at {schema_path}"
        logger.error(msg)
        raise FileNotFoundError(msg)
        
    try:
        with open(schema_path, "r", encoding="utf-8") as f:
            schema_sql = f.read()
    except IOError as e:
        logger.error(f"Failed to read schema file: {e}")
        raise

    logger.info(f"Initializing database at {path}")
    
    conn = None
    try:
        conn = get_connection(path)
        # Execute the complete schema script
        conn.executescript(schema_sql)
        conn.commit()
        
        # Run V2 migrations
        run_migrations(conn)
        logger.info("Database schema & V2 migrations initialized successfully.")
    except sqlite3.Error as e:
        logger.error(f"Database initialization failed: {e}")
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()
