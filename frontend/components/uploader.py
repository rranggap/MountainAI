import streamlit as st

def render_uploader():
    return st.file_uploader("Upload Video", type=["mp4", "mov"])