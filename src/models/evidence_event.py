from datetime import datetime


def _parse(value):
    return datetime.fromisoformat(value) if value else None


def validate_event(data):
    errors = []
    description = (data.get("description") or "").strip()
    location = (data.get("location") or "").strip()
    if not description:
        errors.append("Event description is required.")
    if not location:
        errors.append("Location is required.")

    fields = ("start_time", "end_time")
    parsed = {}
    for field in fields:
        value = (data.get(field) or "").strip()
        try:
            parsed[field] = _parse(value)
        except (ValueError, TypeError):
            parsed[field] = None
            errors.append("Enter valid start and end date/time values.")
    # Mixing timezone-aware and timezone-naive values makes ordering ambiguous.
    if parsed["start_time"] and parsed["end_time"]:
        try:
            if parsed["end_time"] < parsed["start_time"]:
                errors.append("End time must be the same as or later than start time.")
        except TypeError:
            errors.append("Use consistent timezone formats for all event times.")

    range_values = {}
    for field in ("start_earliest", "start_latest", "end_earliest", "end_latest"):
        value = (data.get(field) or "").strip()
        if not value:
            value = ""
        else:
            try:
                _parse(value)
            except (ValueError, TypeError):
                errors.append(f"{field.replace('_', ' ').capitalize()} must be a valid date/time.")
                value = ""
        range_values[field] = value

    # Blank bounds default to the recorded point timestamp. Supplied bounds
    # must bracket the corresponding recorded timestamp.
    for base in ("start", "end"):
        point = parsed.get(f"{base}_time")
        earliest = _parse(range_values[f"{base}_earliest"]) if range_values[f"{base}_earliest"] else point
        latest = _parse(range_values[f"{base}_latest"]) if range_values[f"{base}_latest"] else point
        try:
            if earliest and latest and earliest > latest:
                errors.append(f"Earliest {base} time cannot be later than latest {base} time.")
            if point and earliest and latest and not (earliest <= point <= latest):
                errors.append(f"Recorded {base} time must fall within its estimated time range.")
        except TypeError:
            errors.append("Use consistent timezone formats for all event times and estimated bounds.")

    start_earliest = _parse(range_values["start_earliest"]) if range_values["start_earliest"] else parsed["start_time"]
    end_latest = _parse(range_values["end_latest"]) if range_values["end_latest"] else parsed["end_time"]
    try:
        if start_earliest and end_latest and end_latest < start_earliest:
            errors.append("The estimated event end cannot be earlier than its estimated start.")
    except TypeError:
        errors.append("Use consistent timezone formats for all event times and estimated bounds.")

    try:
        duration = float(data.get("duration_minutes", "0"))
        if duration < 0:
            errors.append("Duration cannot be negative.")
    except (TypeError, ValueError):
        duration = 0
        errors.append("Duration must be a number.")

    return {
        "description": description,
        "start_time": (data.get("start_time") or "").strip(),
        "end_time": (data.get("end_time") or "").strip(),
        **range_values,
        "location": location,
        "duration_minutes": duration,
        "source_type": (data.get("source_type") or "Other").strip() or "Other"
    }, errors
