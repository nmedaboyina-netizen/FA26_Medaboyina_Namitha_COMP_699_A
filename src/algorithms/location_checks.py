def check_location_constraints(events, constraints):
    """Evaluate explicitly entered same/different-location rules.

    This is a text-label comparison, not geospatial or travel-time analysis.
    """
    by_id = {int(event["event_id"]): event for event in events}
    conflicts = []
    for rule in constraints:
        a_id, b_id = int(rule["event_id_1"]), int(rule["event_id_2"])
        if a_id not in by_id or b_id not in by_id:
            continue
        a = (by_id[a_id].get("location") or "").strip().casefold()
        b = (by_id[b_id].get("location") or "").strip().casefold()
        kind = rule["constraint_type"]
        violated = (kind == "SAME_LOCATION" and a != b) or (kind == "DIFFERENT_LOCATION" and a == b)
        if violated:
            expected = "the same" if kind == "SAME_LOCATION" else "different"
            conflicts.append({
                "relationship_id": None,
                "event_id_1": a_id, "event_id_2": b_id,
                "explanation": (
                    f"{kind.replace('_', ' ')} rule violated: Event {a_id} location is "
                    f"'{by_id[a_id].get('location')}', while Event {b_id} location is "
                    f"'{by_id[b_id].get('location')}'. The rule requires {expected} location labels."
                )
            })
    return conflicts
