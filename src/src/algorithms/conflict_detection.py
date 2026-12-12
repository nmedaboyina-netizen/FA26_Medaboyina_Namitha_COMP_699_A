import networkx as nx
from datetime import datetime
from src.algorithms.temporal_checks import check_before
from src.algorithms.location_checks import check_location_constraints
from src.services.graph_service import build_graph


def analyze(events, relationships, location_constraints=None):
    by_id = {int(e["event_id"]): e for e in events}
    graph = build_graph(events, relationships)
    conflicts = []

    for rel in relationships:
        a_id, b_id = int(rel["event_id_1"]), int(rel["event_id_2"])
        if a_id not in by_id or b_id not in by_id:
            continue
        if not check_before(by_id[a_id], by_id[b_id]):
            a = by_id[a_id]
            b = by_id[b_id]
            latest_end = a.get("end_latest") or a["end_time"]
            earliest_start = b.get("start_earliest") or b["start_time"]
            conflicts.append({
                "relationship_id": int(rel["relationship_id"]),
                "event_id_1": a_id, "event_id_2": b_id,
                "explanation": (
                    f"BEFORE rule violated: Event {a_id} has a latest possible end of {latest_end}, "
                    f"but Event {b_id} has an earliest possible start of {earliest_start}. "
                    "The first event must finish at or before the second event starts."
                )
            })

    if not nx.is_directed_acyclic_graph(graph):
        try:
            cycle = nx.find_cycle(graph)
            path = " → ".join(str(edge[0]) for edge in cycle) + f" → {cycle[0][0]}"
            conflicts.append({
                "relationship_id": None,
                "event_id_1": int(cycle[0][0]), "event_id_2": int(cycle[0][1]),
                "explanation": f"Ordering cycle detected ({path}). BEFORE relationships cannot contain a cycle."
            })
        except nx.NetworkXNoCycle:
            pass

    for event in events:
        try:
            start = datetime.fromisoformat(event["start_time"])
            end = datetime.fromisoformat(event["end_time"])
            actual = (end - start).total_seconds() / 60
            stated = float(event["duration_minutes"])
            if abs(actual - stated) > 1.0:
                event_id = int(event["event_id"])
                conflicts.append({
                    "relationship_id": None,
                    "event_id_1": event_id, "event_id_2": event_id,
                    "explanation": (
                        f"Duration check: Event {event_id} spans {actual:g} minutes from its "
                        f"timestamps, but its recorded duration is {stated:g} minutes. "
                        "Review the source record; the system does not change it automatically."
                    )
                })
        except (ValueError, TypeError, KeyError):
            continue

    conflicts.extend(check_location_constraints(events, location_constraints or []))
    return conflicts
