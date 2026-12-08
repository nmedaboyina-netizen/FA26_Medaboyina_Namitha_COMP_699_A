import csv
import io
import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, Response
from src.data_processing.csv_importer import import_csv
from src.data_processing.json_importer import import_json
from src.data_processing.nibrs_transformer import transform_records
from src.services.event_service import list_events, create_events_bulk

bp = Blueprint("datasets", __name__, url_prefix="/data")


@bp.get("/")
def index():
    return render_template("datasets.html")


@bp.post("/import")
def import_data():
    upload = request.files.get("file")
    if not upload or not upload.filename:
        flash("Choose a CSV or JSON file.", "error")
        return redirect(url_for("datasets.index"))
    try:
        name = upload.filename.lower()
        count = import_csv(upload) if name.endswith(".csv") else import_json(upload) if name.endswith(".json") else None
        if count is None:
            raise ValueError("Only CSV and JSON files are supported here.")
        flash(f"Imported {count} evidence events.", "success")
    except ValueError as exc:
        flash(str(exc), "error")
    return redirect(url_for("datasets.index"))


@bp.post("/import-nibrs")
def import_nibrs():
    upload = request.files.get("file")
    if not upload or not upload.filename or not upload.filename.lower().endswith(".csv"):
        flash("Choose a NIBRS CSV file.", "error")
        return redirect(url_for("datasets.index"))
    try:
        text = upload.stream.read().decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames:
            raise ValueError("The NIBRS CSV has no header row.")
        field_map = {
            "incident_date": request.form.get("incident_date_field", "").strip(),
            "incident_hour": request.form.get("incident_hour_field", "").strip(),
            "offense": request.form.get("offense_field", "").strip(),
            "location": request.form.get("location_field", "").strip(),
            "incident_id": request.form.get("incident_id_field", "").strip()
        }
        for required in ("incident_date", "incident_hour", "location"):
            if field_map[required] not in reader.fieldnames:
                raise ValueError(f"Select a valid CSV column for {required.replace('_', ' ')}.")
        transformed, errors = transform_records(list(reader), field_map)
        if not transformed:
            raise ValueError("No rows could be converted. " + " ".join(errors[:5]))
        # All successfully transformed rows are inserted together. Rows that
        # cannot be safely mapped are reported, not assigned guessed values.
        create_events_bulk(transformed)
        message = f"Imported {len(transformed)} NIBRS records."
        if errors:
            message += f" {len(errors)} rows were skipped. First issue: {errors[0]}"
        flash(message, "success" if not errors else "error")
    except (ValueError, UnicodeDecodeError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("datasets.index"))


@bp.get("/export/<kind>")
def export_data(kind):
    events = [dict(x) for x in list_events()]
    if kind == "json":
        return Response(json.dumps(events, indent=2), mimetype="application/json",
                        headers={"Content-Disposition": "attachment; filename=evidence_events.json"})
    if kind == "csv":
        output = io.StringIO()
        fields = ["event_id", "description", "start_time", "end_time",
                  "start_earliest", "start_latest", "end_earliest", "end_latest",
                  "location", "duration_minutes", "source_type", "created_at"]
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(events)
        return Response(output.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=evidence_events.csv"})
    flash("Unsupported format.", "error")
    return redirect(url_for("datasets.index"))
