import os
import sys

import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from api import post_json

st.header("Content planner", anchor=False)
st.caption("Buat rencana konten & caption AI untuk video pendakian")

tab_plan, tab_caption = st.tabs(
    [":material/edit_note: Content planner", ":material/auto_awesome: Caption generator"]
)

# ── Tab 1: Content Planner ──
with tab_plan:
    with st.form("planner_form"):
        st.subheader("Buat rencana konten", anchor=False)

        gunung = st.text_input(
            "Nama gunung",
            placeholder="Contoh: Gunung Semeru",
        )
        gaya = st.selectbox(
            "Gaya konten",
            ["Cinematic", "Vlog", "Storytelling", "Tutorial", "Reels/Shorts", "Timelapse"],
        )
        fokus = st.selectbox(
            "Fokus konten",
            ["Perjalanan", "Sunrise/Sunset", "Camping", "Tips & Trik", "Kuliner Gunung", "Review Gear"],
        )

        submitted = st.form_submit_button(
            "Generate rencana",
            icon=":material/auto_awesome:",
            type="primary",
        )

    if submitted:
        if not gunung:
            st.warning("Masukkan nama gunung terlebih dahulu.")
        else:
            with st.spinner("AI sedang membuat rencana konten..."):
                result = post_json("/api/planner", {
                    "gunung": gunung,
                    "gaya": gaya,
                    "fokus": fokus,
                })

            if result:
                st.success("Rencana konten berhasil dibuat!", icon=":material/check_circle:")

                with st.container(border=True):
                    st.subheader(result.get("title", ""), anchor=False)

                    hook = result.get("hook", "")
                    if hook:
                        st.info(f"**Hook:** {hook}", icon=":material/campaign:")

                    caption = result.get("caption", "")
                    if caption:
                        st.text_area(
                            "Caption",
                            caption,
                            height=150,
                            label_visibility="collapsed",
                        )

                    hashtags = result.get("hashtags", [])
                    if hashtags:
                        st.write("**Hashtags:**")
                        st.code(" ".join(hashtags), language=None)

# ── Tab 2: Caption Generator ──
with tab_caption:
    st.subheader("Generate caption dari teks", anchor=False)

    input_text = st.text_area(
        "Deskripsikan video kamu",
        placeholder="Contoh: Video pendakian gunung Rinjani saat sunrise, cuaca cerah, ada tenda di puncak...",
        height=120,
    )

    if st.button("Generate caption", icon=":material/auto_awesome:", type="primary", key="caption_btn"):
        if not input_text:
            st.warning("Tulis deskripsi video terlebih dahulu.")
        else:
            with st.spinner("Membuat caption..."):
                result = post_json("/api/caption", {"text": input_text})

            if result:
                st.success("Caption berhasil dibuat!", icon=":material/check_circle:")
                with st.container(border=True):
                    st.write(result.get("content", ""))