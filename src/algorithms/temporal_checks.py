from datetime import datetime


def _time(event, key, fallback):
    value = event.get(key) or event.get(fallback)
    return datetime.fromisoformat(value)


def check_before(event_a, event_b):
    """A BEFORE B only when A's latest possible end <= B's earliest possible start."""
    try:
        latest_end_a = _time(event_a, "end_latest", "end_time")
        earliest_start_b = _time(event_b, "start_earliest", "start_time")
        return latest_end_a <= earliest_start_b
    except (TypeError, ValueError):
        return False
