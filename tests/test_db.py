import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from route_optimizer.db import get_connection, save_route, get_route


def test_save_and_retrieve_route_roundtrip(tmp_path):
    db_path = str(tmp_path / "test.db")
    conn = get_connection(db_path)

    stops = [
        {"name": "Depot", "lat": 0.0, "lon": 0.0, "demand": 0},
        {"name": "Stop 1", "lat": 0.0, "lon": 0.01, "demand": 2},
        {"name": "Stop 2", "lat": 0.01, "lon": 0.01, "demand": 1},
    ]

    route_id = save_route(
        conn,
        zone="Zone A",
        naive_km=5.0,
        optimized_km=3.5,
        naive_min=10.0,
        optimized_min=7.0,
        stops=stops,
        naive_order=[0, 1, 2],
        optimized_order=[0, 2, 1],
    )

    row = get_route(conn, route_id)
    assert row is not None
    assert row["zone"] == "Zone A"
    assert row["naive_distance_km"] == 5.0
    assert row["optimized_distance_km"] == 3.5

    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM stops WHERE route_id = ?", (route_id,))
    assert cur.fetchone()[0] == 3

    cur.execute(
        "SELECT COUNT(*) FROM route_stops_sequence WHERE route_id = ? AND variant = 'optimized'",
        (route_id,),
    )
    assert cur.fetchone()[0] == 3

    conn.close()


def test_get_route_returns_none_for_missing_id(tmp_path):
    db_path = str(tmp_path / "test2.db")
    conn = get_connection(db_path)
    assert get_route(conn, 999) is None
    conn.close()
