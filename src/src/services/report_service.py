import json
from src.database.db import get_db


def save_analysis(status, summary, conflicts, events=None, relationships=None,
                  alternatives=None, location_constraints=None):
    db = get_db()
    cur = db.execute(
        """INSERT INTO analysis_runs
           (status, summary, event_snapshot, relationship_snapshot,
            alternatives_snapshot, location_snapshot)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (status, summary,
         json.dumps([dict(row) for row in (events or [])]),
         json.dumps([dict(row) for row in (relationships or [])]),
         json.dumps(alternatives or []),
         json.dumps([dict(row) for row in (location_constraints or [])]))
    )
    analysis_id = cur.lastrowid
    for conflict in conflicts:
        db.execute(
            """INSERT INTO analysis_conflicts
               (analysis_id, relationship_id, event_id_1, event_id_2, explanation)
               VALUES (?, ?, ?, ?, ?)""",
            (analysis_id, conflict.get("relationship_id"), conflict.get("event_id_1"),
             conflict.get("event_id_2"), conflict["explanation"])
        )
    db.execute("UPDATE analysis_runs SET conflict_snapshot=? WHERE analysis_id=?", (json.dumps(conflicts), analysis_id))
    db.commit()
    return analysis_id


def get_analysis(analysis_id):
    db = get_db()
    run = db.execute("SELECT * FROM analysis_runs WHERE analysis_id=?", (analysis_id,)).fetchone()
    conflicts = db.execute(
        "SELECT * FROM analysis_conflicts WHERE analysis_id=? ORDER BY conflict_id", (analysis_id,)
    ).fetchall()
    if run is not None and run["conflict_snapshot"] is not None:
        conflicts = json.loads(run["conflict_snapshot"])
    return run, conflicts


def get_analysis_snapshot(run):
    if run is None:
        return {"events": [], "relationships": [], "alternatives": [], "location_constraints": []}
    keys = set(run.keys())
    if "event_snapshot" not in keys or not run["event_snapshot"]:
        return {"events": [], "relationships": [], "alternatives": [], "location_constraints": []}
    return {
        "events": json.loads(run["event_snapshot"] or "[]"),
        "relationships": json.loads(run["relationship_snapshot"] or "[]"),
        "alternatives": json.loads(run["alternatives_snapshot"] or "[]"),
        "location_constraints": json.loads(run["location_snapshot"] or "[]")
            if "location_snapshot" in keys else []
    }


def list_analysis_runs():
    return get_db().execute("SELECT * FROM analysis_runs ORDER BY analysis_id DESC").fetchall()
