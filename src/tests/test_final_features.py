import io
import json
from src.models.evidence_event import validate_event
from src.data_processing.nibrs_transformer import transform_record


def add_event(client, description, start, end, location="Lab", duration="10",
              **extra):
    data = {
        "description": description, "start_time": start, "end_time": end,
        "location": location, "duration_minutes": duration, "source_type": "Witness"
    }
    data.update(extra)
    return client.post("/events/add", data=data, follow_redirects=True)


def test_estimated_time_range_is_saved_and_used_for_before(client):
    add_event(client, "A", "2026-01-10T09:00", "2026-01-10T09:10",
              end_earliest="2026-01-10T09:10", end_latest="2026-01-10T09:25")
    add_event(client, "B", "2026-01-10T09:20", "2026-01-10T09:30",
              start_earliest="2026-01-10T09:15", start_latest="2026-01-10T09:20")
    client.post("/constraints/add-before", data={"event_a": "1", "event_b": "2"})
    result = client.post("/analysis/run", follow_redirects=True)
    assert b"INCONSISTENT" in result.data
    assert b"latest possible end" in result.data


def test_location_same_rule_detects_mismatch(client):
    add_event(client, "A", "2026-01-10T09:00", "2026-01-10T09:10", location="North Gate")
    add_event(client, "B", "2026-01-10T09:20", "2026-01-10T09:30", location="South Gate")
    client.post("/constraints/add-location", data={
        "event_a": "1", "event_b": "2", "constraint_type": "SAME_LOCATION"
    })
    result = client.post("/analysis/run", follow_redirects=True)
    assert b"INCONSISTENT" in result.data
    assert b"SAME LOCATION rule violated" in result.data


def test_location_different_rule_accepts_different_labels(client):
    add_event(client, "A", "2026-01-10T09:00", "2026-01-10T09:10", location="North Gate")
    add_event(client, "B", "2026-01-10T09:20", "2026-01-10T09:30", location="South Gate")
    client.post("/constraints/add-location", data={
        "event_a": "1", "event_b": "2", "constraint_type": "DIFFERENT_LOCATION"
    })
    result = client.post("/analysis/run", follow_redirects=True)
    assert b"CONSISTENT" in result.data


def test_duration_mismatch_is_reported(client):
    add_event(client, "A", "2026-01-10T09:00", "2026-01-10T09:20", duration="10")
    result = client.post("/analysis/run", follow_redirects=True)
    assert b"INCONSISTENT" in result.data
    assert b"Duration check" in result.data


def test_nibrs_transform_uses_mapped_columns_without_guessing():
    record = {
        "IncidentDate": "2026-01-10", "IncidentHour": "0930",
        "Offense": "Theft", "Location": "Retail store", "IncidentID": "X123"
    }
    mapping = {
        "incident_date": "IncidentDate", "incident_hour": "IncidentHour",
        "offense": "Offense", "location": "Location", "incident_id": "IncidentID"
    }
    event = transform_record(record, mapping)
    assert event["start_time"] == "2026-01-10T09:30"
    assert event["end_time"] == "2026-01-10T09:30"
    assert event["duration_minutes"] == 0
    assert event["source_type"] == "NIBRS"


def test_nibrs_transform_rejects_missing_date():
    try:
        transform_record({"IncidentHour": "0900", "Location": "Store"}, {
            "incident_date": "IncidentDate", "incident_hour": "IncidentHour",
            "location": "Location"
        })
    except ValueError as exc:
        assert "date and incident hour" in str(exc)
    else:
        raise AssertionError("Missing incident date should be rejected")


def test_import_rejects_bad_batch_without_partial_records(client):
    bad_csv = b"description,start_time,end_time,location,duration_minutes\nGood,2026-01-10T09:00,2026-01-10T09:10,Lab,10\nBad,not-a-date,2026-01-10T09:10,Lab,10\n"
    response = client.post("/data/import", data={
        "file": (io.BytesIO(bad_csv), "bad_batch.csv")
    }, content_type="multipart/form-data", follow_redirects=True)
    assert b"CSV row 3" in response.data
    with client.application.app_context():
        from src.database.db import get_db
        assert get_db().execute("SELECT COUNT(*) FROM evidence_events").fetchone()[0] == 0


def test_analysis_history_and_timeline_pages(client):
    add_event(client, "Timeline event", "2026-01-10T09:00", "2026-01-10T09:10")
    assert client.get("/events/timeline").status_code == 200
    client.post("/analysis/run")
    history = client.get("/analysis/")
    assert history.status_code == 200
    assert b"CONSISTENT" in history.data


def test_before_cycle_is_detected(client):
    add_event(client, "A", "2026-01-10T09:00", "2026-01-10T09:10")
    add_event(client, "B", "2026-01-10T09:20", "2026-01-10T09:30")
    client.post("/constraints/add-before", data={"event_a": "1", "event_b": "2"})
    client.post("/constraints/add-before", data={"event_a": "2", "event_b": "1"})
    result = client.post("/analysis/run", follow_redirects=True)
    assert b"INCONSISTENT" in result.data
    assert b"Ordering cycle detected" in result.data


def test_nibrs_csv_mapping_route_imports_only_mapped_rows(client):
    sample = "\n".join([
        "IncDate,IncHour,OffenseName,Place,CaseNo",
        "2026-01-10,0930,Theft,Retail store,C-001",
        ""
    ]).encode("utf-8")
    response = client.post("/data/import-nibrs", data={
        "file": (io.BytesIO(sample), "nibrs.csv"),
        "incident_date_field": "IncDate",
        "incident_hour_field": "IncHour",
        "offense_field": "OffenseName",
        "location_field": "Place",
        "incident_id_field": "CaseNo"
    }, content_type="multipart/form-data", follow_redirects=True)
    assert b"Imported 1 NIBRS records" in response.data
    exported = client.get("/data/export/json")
    assert b"Theft (Incident C-001)" in exported.data
    assert b"2026-01-10T09:30" in exported.data
