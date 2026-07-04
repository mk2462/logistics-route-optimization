import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from route_optimizer.optimizer import (
    route_distance,
    naive_route,
    nearest_neighbor,
    two_opt,
    optimize_route,
)

# A small square of points in convex position -- for points in convex
# position, the optimal open-path tour visits them in perimeter order,
# giving us a known-correct case to validate against.
SQUARE = [
    (0.0, 0.0),    # 0: depot
    (0.0, 0.01),   # 1
    (0.01, 0.01),  # 2
    (0.01, 0.0),   # 3
]


def test_route_distance_visits_in_given_order():
    d = route_distance(SQUARE, [0, 1, 2, 3])
    assert d > 0
    # three edges of a small square, roughly equal legs
    assert 2.5 < d < 4.0


def test_naive_route_uses_input_order():
    order, dist = naive_route(SQUARE)
    assert order == [0, 1, 2, 3]
    assert dist == route_distance(SQUARE, [0, 1, 2, 3])


def test_nearest_neighbor_visits_every_stop_exactly_once():
    order = nearest_neighbor(SQUARE, start_index=0)
    assert sorted(order) == list(range(len(SQUARE)))
    assert order[0] == 0


def test_two_opt_never_increases_distance():
    scrambled = [0, 2, 1, 3]
    original_distance = route_distance(SQUARE, scrambled)
    improved_order, improved_distance = two_opt(SQUARE, scrambled)
    assert improved_distance <= original_distance + 1e-9
    assert sorted(improved_order) == sorted(scrambled)


def test_optimize_route_finds_perimeter_order_on_convex_square():
    order, distance = optimize_route(SQUARE, start_index=0)
    assert sorted(order) == list(range(len(SQUARE)))
    # perimeter order (0,1,2,3) or its mirror (0,3,2,1) are both optimal
    perimeter_distance = route_distance(SQUARE, [0, 1, 2, 3])
    assert distance <= perimeter_distance + 1e-6


def test_optimize_route_beats_or_matches_naive_on_scrambled_input():
    scrambled_points = [SQUARE[0], SQUARE[2], SQUARE[1], SQUARE[3]]
    _, naive_distance = naive_route(scrambled_points)
    _, optimized_distance = optimize_route(scrambled_points, start_index=0)
    assert optimized_distance <= naive_distance + 1e-9


def test_optimize_route_handles_trivial_cases():
    assert optimize_route([], 0) == ([], 0.0)
    assert optimize_route([(0.0, 0.0)], 0) == ([0], 0.0)
