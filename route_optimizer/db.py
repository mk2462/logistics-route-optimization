"""SQLite persistence layer -- schema matches spec.md."""
import sqlite3
from contextlib import contextmanager

SCHEMA = """
CREATE TABLE IF NOT EXISTS routes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  zone TEXT,
  created_at TEXT DEFAULT (datetime('now')),
  naive_distance_km REAL,
  optimized_distance_km REAL,
  naive_time_min REAL,
  optimized_time_min REAL
);

CREATE TABLE IF NOT EXISTS stops (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  route_id INTEGER REFERENCES routes(id),
  name TEXT,
  lat REAL,
  lon REAL,
  demand INTEGER DEFAULT 1,
  zone TEXT
);

CREATE TABLE IF NOT EXISTS route_stops_sequence (
  route_id INTEGER REFERENCES routes(id),
  stop_id INTEGER REFERENCES stops(id),
  sequence_order INTEGER,
  variant TEXT CHECK(variant IN ('naive', 'optimized'))
);
"""


def get_connection(db_path: str = "route_optimizer.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    return conn


@contextmanager
def connect(db_path: str = "route_optimizer.db"):
    """Context-manager wrapper around get_connection -- guarantees the
    connection is closed even if an exception is raised while using it."""
    conn = get_connection(db_path)
    try:
        yield conn
    finally:
        conn.close()


def save_route(
    conn: sqlite3.Connection,
    zone: str,
    naive_km: float,
    optimized_km: float,
    naive_min: float,
    optimized_min: float,
    stops: list,
    naive_order: list,
    optimized_order: list,
) -> int:
    """Persists one computed route (both variants) and its stops. Returns the new route id."""
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO routes (zone, naive_distance_km, optimized_distance_km, naive_time_min, optimized_time_min)
           VALUES (?, ?, ?, ?, ?)""",
        (zone, naive_km, optimized_km, naive_min, optimized_min),
    )
    route_id = cur.lastrowid

    stop_ids = []
    for s in stops:
        cur.execute(
            "INSERT INTO stops (route_id, name, lat, lon, demand, zone) VALUES (?, ?, ?, ?, ?, ?)",
            (route_id, s["name"], s["lat"], s["lon"], s.get("demand", 1), zone),
        )
        stop_ids.append(cur.lastrowid)

    for seq, idx in enumerate(naive_order):
        cur.execute(
            "INSERT INTO route_stops_sequence (route_id, stop_id, sequence_order, variant) VALUES (?, ?, ?, 'naive')",
            (route_id, stop_ids[idx], seq),
        )
    for seq, idx in enumerate(optimized_order):
        cur.execute(
            "INSERT INTO route_stops_sequence (route_id, stop_id, sequence_order, variant) VALUES (?, ?, ?, 'optimized')",
            (route_id, stop_ids[idx], seq),
        )
    conn.commit()
    return route_id


def get_route(conn: sqlite3.Connection, route_id: int) -> dict:
    cur = conn.cursor()
    cur.execute("SELECT * FROM routes WHERE id = ?", (route_id,))
    row = cur.fetchone()
    if row is None:
        return None
    cols = [c[0] for c in cur.description]
    return dict(zip(cols, row))
