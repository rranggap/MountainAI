import streamlit as st
import requests

st.title("Analytics")
try:
    analytics = requests.get("http://localhost:8000/analytics").json()
    views = analytics.get("views", analytics.get("metrics", {}).get("views", 0))
    st.metric("Views", views)
except Exception as e:
    st.error(f"Gagal memuat data analytics: {e}")