import streamlit as st
import requests

st.title("Riwayat Analisis")

API_URL = "http://127.0.0.1:8000/api"

try:
    response = requests.get(f"{API_URL}/history")
    if response.status_code == 200:
        history = response.json()
        if history:
            st.dataframe(history)
        else:
            st.info("Belum ada riwayat analisis.")
    else:
        st.error("Gagal mengambil riwayat.")
except Exception as e:
    st.error(f"Error: {e}")