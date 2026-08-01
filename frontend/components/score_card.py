import streamlit as st

def render_score(score, recommendation):
    st.progress(score / 100)
    st.info(recommendation)