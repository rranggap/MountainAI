import os
import sys

import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from api import post_file

st.header("Transcribe", anchor=False)
st.caption("Ekstrak subtitle dari video secara otomatis menggunakan AI")

uploaded = st.file_uploader(
    "Upload video untuk transkripsi",
    type=["mp4", "avi", "mov", "mkv", "webm"],
    label_visibility="collapsed",
    help="Maks 500 MB. Format: MP4, AVI, MOV, MKV, WEBM",
)

if uploaded:
    st.video(uploaded)

    if st.button("Mulai transkripsi", icon=":material/subtitles:", type="primary"):
        with st.spinner("Mengekstrak audio & transkripsi... (bisa 2-10 menit)"):
            result = post_file("/api/transcribe", uploaded)

        if result and result.get("status") == "sukses":
            st.success("Transkripsi selesai!", icon=":material/check_circle:")

            subtitle = result.get("subtitle", "")
            with st.container(border=True):
                st.subheader("Hasil subtitle", anchor=False)
                st.text_area(
                    "Subtitle",
                    subtitle,
                    height=300,
                    label_visibility="collapsed",
                )

            st.download_button(
                "Download subtitle (.txt)",
                data=subtitle,
                file_name=f"{uploaded.name}_subtitle.txt",
                mime="text/plain",
                icon=":material/download:",
            )
        elif result:
            st.error(result.get("detail", "Transkripsi gagal."))