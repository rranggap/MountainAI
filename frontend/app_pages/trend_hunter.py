import os
import sys

import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from api import get

st.header("Trend hunter", anchor=False)
st.caption("Temukan tren viral, sound populer, dan strategi konten")

tab_trends, tab_sounds, tab_hiking, tab_strategy = st.tabs([
    ":material/trending_up: Tren harian",
    ":material/music_note: Sound viral",
    ":material/hiking: Konten hiking",
    ":material/lightbulb: Strategi",
])

# ── Tab 1: Daily Trends ──
with tab_trends:
    if st.button("Refresh tren", icon=":material/refresh:", key="trend_refresh"):
        st.cache_data.clear()

    @st.cache_data(ttl=300)
    def load_trends():
        return get("/api/trends")

    data = load_trends()
    if data:
        trends = data.get("trends", data) if isinstance(data, dict) else data
        if isinstance(trends, list):
            for t in trends:
                with st.container(border=True):
                    c1, c2 = st.columns([4, 1])
                    c1.write(f"**{t.get('title', t.get('name', 'N/A'))}**")
                    score = t.get("score", t.get("popularity", ""))
                    if score:
                        c2.badge(str(score), color="green")
                    desc = t.get("description", "")
                    if desc:
                        st.caption(desc)
        elif isinstance(trends, dict):
            st.json(trends)
    else:
        st.info("Tidak ada data tren saat ini.", icon=":material/info:")

# ── Tab 2: Viral Sounds ──
with tab_sounds:
    @st.cache_data(ttl=300)
    def load_sounds():
        return get("/api/trends/sounds")

    sounds = load_sounds()
    if sounds:
        sound_list = sounds.get("sounds", sounds) if isinstance(sounds, dict) else sounds
        if isinstance(sound_list, list):
            for s in sound_list:
                with st.container(border=True):
                    name = s.get("name", s.get("title", "Unknown"))
                    st.write(f":material/music_note: **{name}**")
                    artist = s.get("artist", "")
                    if artist:
                        st.caption(f"oleh {artist}")
        elif isinstance(sound_list, dict):
            st.json(sound_list)
    else:
        st.info("Tidak ada data sound viral.", icon=":material/info:")

# ── Tab 3: Hiking Content ──
with tab_hiking:
    @st.cache_data(ttl=300)
    def load_hiking():
        return get("/api/trends/hiking")

    hiking = load_hiking()
    if hiking:
        items = hiking.get("content", hiking) if isinstance(hiking, dict) else hiking
        if isinstance(items, list):
            for h in items:
                with st.container(border=True):
                    st.write(f"**{h.get('title', 'N/A')}**")
                    desc = h.get("description", h.get("caption", ""))
                    if desc:
                        st.write(desc)
        elif isinstance(items, dict):
            st.json(items)
    else:
        st.info("Tidak ada data konten hiking.", icon=":material/info:")

# ── Tab 4: Strategy ──
with tab_strategy:
    topic = st.text_input(
        "Topik strategi",
        placeholder="Contoh: pendakian gunung semeru",
    )

    if st.button("Generate strategi", icon=":material/auto_awesome:", type="primary", key="strat_btn"):
        if not topic:
            st.warning("Masukkan topik terlebih dahulu.")
        else:
            with st.spinner("AI sedang membuat strategi..."):
                result = get(f"/api/trends/strategy?topic={topic}")

            if result:
                st.success("Strategi berhasil dibuat!", icon=":material/check_circle:")
                strategy = result.get("strategy", result)
                if isinstance(strategy, str):
                    st.write(strategy)
                elif isinstance(strategy, dict):
                    for k, v in strategy.items():
                        st.write(f"**{k}:** {v}")
                elif isinstance(strategy, list):
                    for item in strategy:
                        st.write(f"- {item}")