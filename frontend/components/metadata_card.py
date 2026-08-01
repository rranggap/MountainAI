import streamlit as st

def render_metadata(metadata):
    st.metric("Durasi", f"{metadata['duration']:.2f} detik")
    st.metric("FPS", metadata["fps"])
    st.metric("Resolusi", metadata["resolution"])
    st.metric("Ukuran", f"{metadata['size']:.2f} MB")