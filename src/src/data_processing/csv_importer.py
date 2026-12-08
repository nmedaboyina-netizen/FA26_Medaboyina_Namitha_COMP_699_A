import csv
from src.models.evidence_event import validate_event
from src.services.event_service import create_events_bulk

REQUIRED = {"description", "start_time", "end_time", "location", "duration_minutes"}


def import_csv(upload):
    try:
        reader = csv.DictReader(line.decode("utf-8-sig") for line in upload.stream)
        if not reader.fieldnames or not REQUIRED.issubset(set(reader.fieldnames)):
            raise ValueError("CSV requires columns: " + ", ".join(sorted(REQUIRED)))
        validated = []
        for number, row in enumerate(reader, start=2):
            event, errors = validate_event(row)
            if errors:
                raise ValueError(f"CSV row {number}: " + " ".join(errors))
            validated.append(event)
        return create_events_bulk(validated)
    except UnicodeDecodeError as exc:
        raise ValueError("CSV must use UTF-8 text encoding.") from exc
