import streamlit as st

def render_vision(vision):
    st.metric("Brightness", vision["brightness"])
    st.metric("Scene", vision["scene_count"])