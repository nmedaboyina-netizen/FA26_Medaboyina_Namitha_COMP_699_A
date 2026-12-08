import json
from src.models.evidence_event import validate_event
from src.services.event_service import create_events_bulk


def import_json(upload):
    try:
        rows = json.load(upload)
    except (ValueError, UnicodeDecodeError) as exc:
        raise ValueError("Invalid JSON file.") from exc
    if not isinstance(rows, list):
        raise ValueError("JSON must contain a list of event objects.")
    validated = []
    for number, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise ValueError(f"JSON record {number} must be an object.")
        event, errors = validate_event(row)
        if errors:
            raise ValueError(f"JSON record {number}: " + " ".join(errors))
        validated.append(event)
    return create_events_bulk(validated)
