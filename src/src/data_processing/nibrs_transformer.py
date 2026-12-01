from datetime import datetime


def transform_record(record, field_map):
    """Map one NIBRS-like row using user-selected source column names.

    Required mapped fields: incident_date and incident_hour. Optional fields:
    offense, location, and incident_id. No time, duration, or location is guessed.
    """
    def get(logical_name):
        source_name = field_map.get(logical_name)
        return (record.get(source_name) or "").strip() if source_name else ""

    date_value = get("incident_date")
    hour_value = get("incident_hour")
    if not date_value or not hour_value:
        raise ValueError("Mapped incident date and incident hour values are required.")

    parsed = None
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%Y%m%d"):
        try:
            parsed = datetime.strptime(date_value, fmt)
            break
        except ValueError:
            continue
    if parsed is None:
        raise ValueError(f"Unsupported incident date '{date_value}'. Use YYYY-MM-DD or MM/DD/YYYY.")

    raw_hour = hour_value.strip()
    if ":" in raw_hour:
        pieces = raw_hour.split(":")
        if len(pieces) != 2 or not all(piece.isdigit() for piece in pieces):
            raise ValueError(f"Unsupported incident hour '{hour_value}'. Use HH, HHMM, or H:MM.")
        hour_digits = pieces[0].zfill(2) + pieces[1].zfill(2)
    else:
        hour_digits = raw_hour
        if len(hour_digits) == 1:
            hour_digits = "0" + hour_digits
    if len(hour_digits) not in (2, 4) or not hour_digits.isdigit():
        raise ValueError(f"Unsupported incident hour '{hour_value}'. Use HH or HHMM.")
    hour = int(hour_digits[:2])
    minute = int(hour_digits[2:]) if len(hour_digits) == 4 else 0
    if hour > 23 or minute > 59:
        raise ValueError(f"Incident hour '{hour_value}' is outside the 24-hour clock.")
    incident_time = parsed.replace(hour=hour, minute=minute).isoformat(timespec="minutes")

    offense = get("offense") or "NIBRS incident"
    location = get("location")
    if not location:
        raise ValueError("Map a location-type field or provide a location value before importing.")
    incident_id = get("incident_id")
    description = f"{offense}" + (f" (Incident {incident_id})" if incident_id else "")
    return {
        "description": description,
        "start_time": incident_time,
        "end_time": incident_time,
        "location": location,
        "duration_minutes": 0,
        "source_type": "NIBRS",
        "nibrs_incident_id": incident_id
    }


def transform_records(records, field_map):
    transformed, errors = [], []
    for row_number, record in enumerate(records, start=2):
        try:
            transformed.append(transform_record(record, field_map))
        except ValueError as exc:
            errors.append(f"Row {row_number}: {exc}")
    return transformed, errors
