"""Route construction and improvement heuristics (TSP-style, open path).

MVP method: nearest-neighbor construction followed by 2-opt local search.
Does not guarantee a globally optimal route -- a deliberate, documented
trade-off of simplicity/speed over exactness (see spec.md).
"""
from .distance import haversine_km

Point = tuple  # (lat: float, lon: float)


def route_distance(points: list, order: list) -> float:
    """Total distance of an open path (no return to start) visiting
    points in the given order (a permutation of indices into `points`)."""
    total = 0.0
    for i in range(len(order) - 1):
        a = points[order[i]]
        b = points[order[i + 1]]
        total += haversine_km(a[0], a[1], b[0], b[1])
    return total


def naive_route(points: list) -> tuple:
    """Baseline: visit stops in the order given (no optimization)."""
    order = list(range(len(points)))
    return order, route_distance(points, order)


def nearest_neighbor(points: list, start_index: int = 0) -> list:
    """Greedy construction: always visit the nearest unvisited stop."""
    n = len(points)
    unvisited = set(range(n))
    unvisited.discard(start_index)
    order = [start_index]
    current = start_index
    while unvisited:
        nxt = min(
            unvisited,
            key=lambda j: haversine_km(points[current][0], points[current][1], points[j][0], points[j][1]),
        )
        order.append(nxt)
        unvisited.discard(nxt)
        current = nxt
    return order


def two_opt(points: list, order: list, max_passes: int = 50) -> tuple:
    """Local search improvement: repeatedly reverse a segment if it
    shortens the total route, until no improving move is found or
    max_passes is reached. Never increases total distance."""
    best = order[:]
    best_distance = route_distance(points, best)
    n = len(best)
    for _ in range(max_passes):
        improved = False
        for i in range(1, n - 2):
            for j in range(i + 1, n - 1):
                candidate = best[:i] + best[i : j + 1][::-1] + best[j + 1 :]
                candidate_distance = route_distance(points, candidate)
                if candidate_distance < best_distance - 1e-9:
                    best = candidate
                    best_distance = candidate_distance
                    improved = True
        if not improved:
            break
    return best, best_distance


def optimize_route(points: list, start_index: int = 0) -> tuple:
    """Nearest-neighbor construction + 2-opt improvement.

    Returns (order, total_distance_km).
    """
    if len(points) < 2:
        return list(range(len(points))), 0.0
    nn_order = nearest_neighbor(points, start_index)
    return two_opt(points, nn_order)
