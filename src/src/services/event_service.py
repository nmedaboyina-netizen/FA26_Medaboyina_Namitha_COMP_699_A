from src.database.db import get_db

EVENT_FIELDS = (
    "description", "start_time", "end_time", "start_earliest", "start_latest",
    "end_earliest", "end_latest", "location", "duration_minutes", "source_type"
)


def list_events():
    return get_db().execute("SELECT * FROM evidence_events ORDER BY start_time,event_id").fetchall()


def get_event(event_id):
    return get_db().execute("SELECT * FROM evidence_events WHERE event_id=?", (event_id,)).fetchone()


def create_event(event):
    values = [event.get(field) if event.get(field) != "" else None for field in EVENT_FIELDS]
    db = get_db()
    cur = db.execute(
        """INSERT INTO evidence_events
           (description,start_time,end_time,start_earliest,start_latest,end_earliest,end_latest,
            location,duration_minutes,source_type)
           VALUES (?,?,?,?,?,?,?,?,?,?)""", values
    )
    db.commit()
    return cur.lastrowid


def update_event(event_id, event):
    values = [event.get(field) if event.get(field) != "" else None for field in EVENT_FIELDS]
    db = get_db()
    db.execute(
        """UPDATE evidence_events SET description=?,start_time=?,end_time=?,
           start_earliest=?,start_latest=?,end_earliest=?,end_latest=?,
           location=?,duration_minutes=?,source_type=? WHERE event_id=?""",
        values + [event_id]
    )
    db.commit()


def delete_event(event_id):
    db = get_db()
    db.execute("DELETE FROM evidence_events WHERE event_id=?", (event_id,))
    db.commit()


def create_events_bulk(events):
    """Insert a validated batch in one transaction; no partial import on failure."""
    db = get_db()
    values = [[event.get(field) if event.get(field) != "" else None for field in EVENT_FIELDS] for event in events]
    try:
        db.executemany(
            """INSERT INTO evidence_events
               (description,start_time,end_time,start_earliest,start_latest,end_earliest,end_latest,
                location,duration_minutes,source_type)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            values
        )
        db.commit()
    except Exception:
        db.rollback()
        raise
    return len(values)
