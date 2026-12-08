import sqlite3
from pathlib import Path
from flask import current_app, g
from config import DATABASE_PATH

def get_db():
    if "db" not in g:
        path = current_app.config.get("DATABASE", str(DATABASE_PATH))
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    db = get_db()
    db.executescript(schema)
    # Migrate databases from earlier milestones without removing user records.
    event_columns = {row["name"] for row in db.execute("PRAGMA table_info(evidence_events)").fetchall()}
    for column in ("start_earliest", "start_latest", "end_earliest", "end_latest"):
        if column not in event_columns:
            db.execute(f"ALTER TABLE evidence_events ADD COLUMN {column} TEXT")
    analysis_columns = {row["name"] for row in db.execute("PRAGMA table_info(analysis_runs)").fetchall()}
    for column in ("event_snapshot", "relationship_snapshot", "alternatives_snapshot", "location_snapshot"):
        if column not in analysis_columns:
            db.execute(f"ALTER TABLE analysis_runs ADD COLUMN {column} TEXT NOT NULL DEFAULT '[]'")
    if "conflict_snapshot" not in analysis_columns:
        db.execute("ALTER TABLE analysis_runs ADD COLUMN conflict_snapshot TEXT")
    db.commit()

def init_app(app):
    app.teardown_appcontext(close_db)
