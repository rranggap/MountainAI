import streamlit as st
import requests

st.set_page_config(page_title="MountainAI Creator Studio", page_icon="🏔️", layout="centered")
st.title("🏔️ MountainAI Creator Studio (Local Stack)")
st.caption("Didukung oleh FastAPI, Streamlit, SQLite, dan Ollama Lokal")

# Form Input Kreator
gunung = st.text_input("Nama Gunung / Destinasi:", placeholder="Contoh: Gunung Sindoro")
gaya = st.selectbox("Gaya Bahasa Konten:", ["Santai Anak Gunung", "Estetik", "Edukasi"])
fokus = st.text_input("Poin Unik Konten:", placeholder="Contoh: Info mata air di pos 3")

if st.button("Racik Konten via Local AI 🚀"):
    if gunung:
        with st.spinner("Mengirim data ke server FastAPI & diproses Ollama lokal..."):
            try:
                # Mengirim request ke backend FastAPI
                backend_url = "http://127.0.0.1:8000/api/planner"
                payload = {"gunung": gunung, "fokus": fokus, "gaya": gaya}
                
                response = requests.post(backend_url, json=payload)
                
                if response.status_code == 200:
                    data = response.json()
                    st.success("Hasil Otomatisasi AI Lokal:")
                    st.markdown(data["result"])
                else:
                    st.error(f"Server backend mengembalikan error: {response.status_code}")
            except Exception as e:
                st.error(f"Gagal terhubung ke Backend FastAPI. Pastikan server backend sudah dinyalakan! Error: {e}")
    else:
        st.warning("Mohon isi nama gunung terlebih dahulu.")