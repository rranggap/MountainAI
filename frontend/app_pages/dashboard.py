import streamlit as st
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from api import get

st.header("Dashboard", anchor=False)
st.caption("Ringkasan performa analisis video MountainAI")

data = get("/dashboard/summary")

if data:
    # --- KPI row ---
    cols = st.columns(4)
    cols[0].metric("Total video", data.get("total_videos", 0), border=True)
    cols[1].metric("Total objek", data.get("total_objects", 0), border=True)
    cols[2].metric(
        "Avg hook score",
        f"{data.get('avg_hook_score', 0):.1f}",
        border=True,
    )
    cols[3].metric(
        "Avg FYP score",
        f"{data.get('avg_fyp_score', 0):.1f}",
        border=True,
    )

    st.divider()

    # --- Trend chart ---
    trend = data.get("trend_data")
    if trend:
        st.subheader("Tren analisis", anchor=False)
        st.line_chart(trend, height=320)

    # --- Recent analyses ---
    recent = data.get("recent_analyses", [])
    if recent:
        st.subheader("Analisis terbaru", anchor=False)
        for item in recent:
            with st.container(border=True):
                c1, c2, c3 = st.columns([3, 1, 1])
                c1.write(f"**{item.get('filename', 'N/A')}**")
                c2.badge(
                    f"Hook {item.get('hook_score', 0)}",
                    color="green" if item.get("hook_score", 0) >= 7 else "orange",
                )
                c3.write(item.get("created_at", ""))
else:
    st.info(
        "Belum ada data. Mulai analisis video pertamamu di halaman **Video analyzer**.",
        icon=":material/info:",
    )