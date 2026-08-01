import os
import sys

import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from api import get

st.header("History", anchor=False)
st.caption("Riwayat semua analisis video yang pernah dilakukan")

if st.button("Refresh", icon=":material/refresh:"):
    st.cache_data.clear()


@st.cache_data(ttl=60)
def load_history():
    return get("/api/history")


data = load_history()

if data:
    items = data.get("history", data) if isinstance(data, dict) else data

    if isinstance(items, list) and items:
        for item in items:
            with st.container(border=True):
                c1, c2, c3 = st.columns([3, 1, 1])

                filename = item.get("filename", item.get("name", "N/A"))
                c1.write(f"**{filename}**")

                hook = item.get("hook_score", item.get("score", ""))
                if hook:
                    c2.badge(
                        f"Hook {hook}",
                        color="green" if isinstance(hook, (int, float)) and hook >= 7 else "orange",
                    )

                created = item.get("created_at", item.get("date", ""))
                if created:
                    c3.caption(str(created))

                analysis = item.get("analysis", item.get("summary", ""))
                if analysis:
                    with st.expander("Detail analisis"):
                        st.write(analysis)
    elif isinstance(items, dict):
        st.json(items)
    else:
        st.info("Belum ada riwayat analisis.", icon=":material/info:")
else:
    st.info(
        "Belum ada riwayat. Mulai analisis video di halaman **Video analyzer**.",
        icon=":material/info:",
    )