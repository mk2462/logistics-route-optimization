"""Streamlit dashboard -- naive vs. optimized route comparison.

Demo data is synthetic (see data/sample_stops.csv) -- never real client,
customer, or employer operational data.
"""
import io
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
import folium
from streamlit_folium import st_folium

APP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(APP_DIR))

from route_optimizer.distance import estimate_time_minutes
from route_optimizer.optimizer import naive_route, optimize_route, route_distance
from route_optimizer.db import get_connection, save_route

st.set_page_config(page_title="Logistics Route Optimizer", layout="wide")

st.title("Logistics Route Optimizer")
st.caption(
    "Personal project exploring vehicle routing optimization, motivated by "
    "hands-on route-planning experience during a supply chain operations "
    "internship. This is a new, independent tool -- not the system used "
    "there, and was not deployed by any employer."
)
st.warning(
    "Demo data below is **synthetic** -- generated for illustration only. "
    "It does not represent any real client, customer, or employer data.",
    icon="⚠️",
)

with st.sidebar:
    st.header("Stops")
    uploaded = st.file_uploader("Upload a CSV (name, lat, lon, demand, zone)", type="csv")
    use_sample = st.checkbox("Use bundled synthetic sample data", value=uploaded is None)

if uploaded is not None and not use_sample:
    df = pd.read_csv(uploaded)
else:
    df = pd.read_csv(APP_DIR / "data" / "sample_stops.csv")

st.subheader("Input stops")
st.dataframe(df, use_container_width=True)

points = list(zip(df["lat"], df["lon"]))
names = list(df["name"])

if len(points) < 2:
    st.info("Add at least 2 stops (including the depot) to compute a route.")
else:
    naive_order, naive_km = naive_route(points)
    optimized_order, optimized_km = optimize_route(points, start_index=0)

    naive_min = estimate_time_minutes(naive_km)
    optimized_min = estimate_time_minutes(optimized_km)

    improvement_pct = (
        ((naive_km - optimized_km) / naive_km * 100.0) if naive_km > 0 else 0.0
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Naive distance", f"{naive_km:.2f} km", f"{naive_min:.0f} min est.")
    col2.metric("Optimized distance", f"{optimized_km:.2f} km", f"{optimized_min:.0f} min est.")
    col3.metric("Improvement", f"{improvement_pct:.1f}%")

    st.caption(
        f"Time estimates assume a constant {30.0:.0f} km/h average speed "
        "(an MVP assumption, not measured data)."
    )

    map_col1, map_col2 = st.columns(2)

    def build_map(order, color):
        path_points = [points[i] for i in order]
        center = path_points[0]
        m = folium.Map(location=center, zoom_start=13)
        folium.PolyLine(path_points, color=color, weight=4).add_to(m)
        for idx_in_order, point_idx in enumerate(order):
            folium.Marker(
                points[point_idx],
                tooltip=f"{idx_in_order + 1}. {names[point_idx]}",
            ).add_to(m)
        return m

    with map_col1:
        st.markdown("**Naive route** (input order)")
        st_folium(build_map(naive_order, "red"), width=380, height=400, key="naive_map")

    with map_col2:
        st.markdown("**Optimized route** (nearest-neighbor + 2-opt)")
        st_folium(build_map(optimized_order, "green"), width=380, height=400, key="optimized_map")

    st.subheader("Optimized stop sequence")
    sequence_df = pd.DataFrame(
        {
            "order": range(1, len(optimized_order) + 1),
            "stop": [names[i] for i in optimized_order],
        }
    )
    st.dataframe(sequence_df, use_container_width=True)

    csv_buffer = io.StringIO()
    sequence_df.to_csv(csv_buffer, index=False)
    st.download_button(
        "Download optimized route (CSV)",
        csv_buffer.getvalue(),
        file_name="optimized_route.csv",
        mime="text/csv",
    )

    if st.button("Save this run to the database"):
        conn = get_connection(str(APP_DIR / "route_optimizer.db"))
        stops_for_db = [
            {"name": n, "lat": lat, "lon": lon}
            for n, (lat, lon) in zip(names, points)
        ]
        route_id = save_route(
            conn,
            zone=str(df["zone"].iloc[0]) if "zone" in df.columns else "unspecified",
            naive_km=naive_km,
            optimized_km=optimized_km,
            naive_min=naive_min,
            optimized_min=optimized_min,
            stops=stops_for_db,
            naive_order=naive_order,
            optimized_order=optimized_order,
        )
        conn.close()
        st.success(f"Saved as route #{route_id} in route_optimizer.db")
