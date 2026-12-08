import networkx as nx
from datetime import datetime
from src.services.graph_service import build_graph


def generate_alternatives(events, relationships, limit=5):
    """Bounded enumeration of orders consistent with rules and recorded start times."""
    graph = build_graph(events, relationships)
    if not events or limit <= 0 or len(events) > 100:
        return []
    # Chronological precedence is mandatory when recorded starts differ.
    groups = {}
    for event in events:
        if event.get('start_time'):
            groups.setdefault(datetime.fromisoformat(event['start_time']), []).append(int(event['event_id']))
    ordered = sorted(groups)
    for a, b in zip(ordered, ordered[1:]):
        graph.add_edges_from((i, j) for i in groups[a] for j in groups[b])
    if not nx.is_directed_acyclic_graph(graph):
        return []
    results = []
    for order in nx.all_topological_sorts(graph):
        results.append([int(x) for x in order])
        if len(results) >= limit:
            break
    return results
