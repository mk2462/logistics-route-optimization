# Logistics Route Optimizer

Personal project exploring vehicle routing optimization, motivated by hands-on
route-planning experience during a supply chain operations internship. **This
is a new, independent tool — it is not the system used at that internship,
was not deployed there, and did not exist at the time.**

Given a list of stops, it computes an optimized visiting order (nearest-neighbor
construction + 2-opt local search) and compares it against a naive baseline
(input order), showing the real distance/time delta.

> **Demo data is synthetic.** `data/sample_stops.csv` is a made-up stop list
> for illustration only — it is not real client, customer, or employer data.

## Status

MVP — built and verified running locally (see below). Not yet deployed to a
public host. See `../portfolio-engine/projects/logistics-route-optimization/status.md`
for the current stage.

## Installation

```bash
cd portfolio-projects/logistics-route-optimization
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running locally

```bash
source .venv/bin/activate
streamlit run app.py
```

Opens at `http://localhost:8501`. Check "Use bundled synthetic sample data"
(on by default) or upload your own CSV with columns `name, lat, lon, demand, zone`.

## Running tests

```bash
source .venv/bin/activate
python -m pytest tests/ -v
```

22 tests covering: haversine distance correctness, the optimization heuristic
(every stop visited exactly once, 2-opt never increases distance, matches the
known-optimal solution for a convex test case), the SQLite persistence layer
(save/retrieve roundtrip, connection always closes even on error), and input
validation (missing columns, non-numeric or out-of-range lat/lon, empty names).

## Test / demo data

`data/sample_stops.csv` — 9 synthetic stops (1 depot + 8 stops) in a single
zone, with plausible but entirely made-up coordinates. Not tied to any real
business.

## Architecture

- `route_optimizer/distance.py` — haversine great-circle distance
- `route_optimizer/optimizer.py` — nearest-neighbor construction + 2-opt local search
- `route_optimizer/db.py` — SQLite persistence (schema in `spec.md`); `connect()` is a
  context-manager wrapper that guarantees the connection closes even on error
- `route_optimizer/validation.py` — validates uploaded stop data (required
  columns, numeric/in-range lat/lon, non-empty names), raising a friendly,
  user-facing error rather than crashing
- `app.py` — Streamlit dashboard: upload/sample data, side-by-side naive vs.
  optimized route maps (Folium), summary metrics, CSV export, save-to-DB

Full spec (business case, architecture, roadmap): see
`../portfolio-engine/projects/logistics-route-optimization/spec.md`.

## Known limitations

Nearest-neighbor + 2-opt is a heuristic — it does not guarantee a globally
optimal route (a deliberate simplicity/speed trade-off, not an oversight).
Time estimates assume a constant 30 km/h average speed, an MVP assumption,
not measured real-world data.

## License

MIT — see `LICENSE`.
