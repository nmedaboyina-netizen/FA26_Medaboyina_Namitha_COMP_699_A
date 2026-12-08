import json
import csv
import io
from flask import Blueprint, render_template, redirect, url_for, abort, Response
from src.services.event_service import list_events
from src.services.constraint_service import get_relationships
from src.services.location_constraint_service import get_location_constraints
from src.algorithms.conflict_detection import analyze
from src.algorithms.alternative_timelines import generate_alternatives
from src.services.report_service import save_analysis, get_analysis, get_analysis_snapshot, list_analysis_runs

bp = Blueprint("analysis", __name__, url_prefix="/analysis")


@bp.get("/")
def history():
    return render_template("analysis/history.html", runs=list_analysis_runs())


@bp.post("/run")
def run():
    events = [dict(row) for row in list_events()]
    relationships = [dict(row) for row in get_relationships()]
    location_constraints = [dict(row) for row in get_location_constraints()]
    conflicts = analyze(events, relationships, location_constraints)
    status = "INCONSISTENT" if conflicts else ("CONSISTENT" if events else "NO DATA")
    summary = f"Checked {len(events)} evidence events, {len(relationships)} BEFORE rules, and {len(location_constraints)} location rules."
    if not events:
        summary += " Add evidence events before relying on an analysis result."
    ordering_conflicts = [
        conflict for conflict in conflicts
        if conflict.get("relationship_id") is not None
        or "Ordering cycle detected" in conflict.get("explanation", "")
    ]
    alternatives = generate_alternatives(events, relationships) if events and not conflicts else []
    analysis_id = save_analysis(status, summary, conflicts, events, relationships, alternatives, location_constraints)
    return redirect(url_for("analysis.results", analysis_id=analysis_id))


@bp.get("/<int:analysis_id>")
def results(analysis_id):
    run_record, conflicts = get_analysis(analysis_id)
    if run_record is None:
        abort(404)
    snapshot = get_analysis_snapshot(run_record)
    events = snapshot["events"]
    relationships = snapshot["relationships"]
    location_constraints = snapshot.get("location_constraints", [])
    alternatives = snapshot["alternatives"]
    names = {int(event["event_id"]): event["description"] for event in events}
    return render_template(
        "analysis/results.html", run=run_record, conflicts=conflicts,
        alternatives=alternatives, event_names=names, events=events,
        relationships=relationships, location_constraints=location_constraints
    )


@bp.get("/<int:analysis_id>/export")
def export(analysis_id):
    run_record, conflicts = get_analysis(analysis_id)
    if run_record is None:
        abort(404)
    snapshot = get_analysis_snapshot(run_record)
    payload = {
        "analysis_id": analysis_id,
        "analysis_time": run_record["analysis_time"],
        "status": run_record["status"],
        "summary": run_record["summary"],
        "events": snapshot["events"],
        "relationships": snapshot["relationships"],
        "location_constraints": snapshot.get("location_constraints", []),
        "conflicts": [dict(conflict) for conflict in conflicts],
        "candidate_alternative_orders": snapshot["alternatives"],
        "note": "Computational analysis only; this output is not a conclusion about guilt or evidence reliability."
    }
    return Response(
        json.dumps(payload, indent=2, default=str),
        mimetype="application/json",
        headers={"Content-Disposition": f"attachment; filename=timeline_analysis_{analysis_id}.json"}
    )


@bp.get("/<int:analysis_id>/export/csv")
def export_csv(analysis_id):
    run, conflicts = get_analysis(analysis_id)
    if run is None:
        abort(404)
    snapshot = get_analysis_snapshot(run)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["analysis_id", "status", "record_type", "details_json"])
    writer.writerow([analysis_id, run["status"], "summary", json.dumps(run["summary"])])
    for kind, records in {**snapshot, "conflicts": conflicts}.items():
        for record in records:
            writer.writerow([analysis_id, run["status"], kind, json.dumps(dict(record) if hasattr(record, "keys") else record)])
    return Response(output.getvalue(), mimetype="text/csv", headers={"Content-Disposition": f"attachment; filename=timeline_analysis_{analysis_id}.csv"})
