from src.database.db import get_db


def list_location_constraints():
    return get_db().execute("""
        SELECT c.*, a.description AS event_a, b.description AS event_b
        FROM location_constraints c
        JOIN evidence_events a ON a.event_id=c.event_id_1
        JOIN evidence_events b ON b.event_id=c.event_id_2
        ORDER BY c.location_constraint_id
    """).fetchall()


def get_location_constraints():
    return get_db().execute("SELECT * FROM location_constraints ORDER BY location_constraint_id").fetchall()


def add_location_constraint(event_a, event_b, constraint_type, description=""):
    if event_a == event_b:
        raise ValueError("Choose two different evidence events.")
    if constraint_type not in ("SAME_LOCATION", "DIFFERENT_LOCATION"):
        raise ValueError("Choose a supported location rule.")
    db = get_db()
    found = db.execute("SELECT COUNT(*) FROM evidence_events WHERE event_id IN (?,?)",
                       (event_a, event_b)).fetchone()[0]
    if found != 2:
        raise ValueError("Select two existing evidence events.")
    try:
        cur = db.execute("""INSERT INTO location_constraints
            (event_id_1,event_id_2,constraint_type,description) VALUES (?,?,?,?)""",
            (event_a, event_b, constraint_type, description))
        db.commit()
        return cur.lastrowid
    except Exception as exc:
        db.rollback()
        raise ValueError("This location rule already exists or is invalid.") from exc
