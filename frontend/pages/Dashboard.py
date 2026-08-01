import streamlit as st
import requests

st.title("Dashboard")

try:
    response = requests.get("http://127.0.0.1:8000/dashboard/summary")
    if response.status_code == 200:
        data = response.json()
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Video", data.get("total_videos", 0))
        col2.metric("Total Objek", data.get("total_objects", 0))
        col3.metric("Avg Hook Score", f"{data.get('avg_hook_score', 0):.1f}")
        
        st.subheader("Tren Analisis")
        st.line_chart(data.get("trend_data", []))
    else:
        st.error("Gagal mengambil data dashboard")
except Exception as e:
    st.error(f"Error: {e}")