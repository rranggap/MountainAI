import os
import sys

import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from api import post_file, API

st.header("AI Video Editor", anchor=False)
st.caption("Unggah video untuk mendapatkan rekomendasi editing AI dan memproses video secara otomatis.")

uploaded = st.file_uploader(
    "Upload video",
    type=["mp4", "avi", "mov", "mkv", "webm"],
    label_visibility="collapsed",
    help="Maks 500 MB. Format: MP4, AVI, MOV, MKV, WEBM",
)

if uploaded:
    st.video(uploaded)

    # Buat dua tab: Rekomendasi & Auto-Edit
    t1, t2 = st.tabs(["💡 Rekomendasi AI", "🎬 Auto-Edit"])

    with t1:
        st.subheader("Rekomendasi Editing AI", anchor=False)
        st.write("AI akan menganalisis visual, objek, metadata, dan teks untuk memberikan saran pengeditan.")

        if st.button("Dapatkan Rekomendasi", type="primary", key="btn_rec"):
            with st.spinner("AI sedang merumuskan rekomendasi..."):
                res = post_file("/video/edit/recommendations", uploaded)

            if res and res.get("success"):
                st.success("Rekomendasi berhasil dibuat!", icon=":material/check_circle:")
                
                # Summary Analisis Singkat
                summary = res.get("analysis_summary", {})
                st.write("**Ringkasan Video:**")
                st.write(f"- **Skor Konten:** {summary.get('score', 'N/A')}/100")
                st.write(f"- **Objek Terdeteksi:** {', '.join(summary.get('objects_detected', [])) or 'Tidak ada'}")
                
                recs = res.get("recommendations", [])
                st.write("**Rekomendasi Tindakan:**")
                for r in recs:
                    priority = r.get("priority", "medium").upper()
                    color = "red" if priority == "HIGH" else "orange" if priority == "MEDIUM" else "green"
                    
                    with st.container(border=True):
                        st.markdown(f"**Jenis Edit:** `{r.get('type')}` (Priority: :{color}[{priority}])")
                        st.markdown(f"**Rekomendasi:** {r.get('description')}")
                        st.markdown(f"**Alasan:** *{r.get('reason')}*")
                        if r.get("params"):
                            st.code(f"Parameter: {r.get('params')}", language="json")
            elif res:
                st.error(res.get("detail", "Gagal mendapatkan rekomendasi."))

    with t2:
        st.subheader("Auto-Edit Video Instan", anchor=False)
        st.write("Biarkan AI mengaplikasikan filter koreksi video (brightness, contrast, denoise, dll) secara otomatis.")

        if st.button("Proses Video dengan AI", type="primary", key="btn_edit"):
            with st.spinner("Mengedit video dengan FFmpeg + AI... (bisa beberapa menit)"):
                res = post_file("/video/edit/auto", uploaded)

            if res and res.get("success"):
                st.success("Video berhasil di-edit!", icon=":material/check_circle:")
                
                # Tampilkan hasil edit
                filename = res.get("output_filename")
                video_url = f"{API}/outputs/edited/{filename}"
                
                st.video(video_url)
                st.write("**Operasi yang dijalankan AI:**")
                for op in res.get("operations", []):
                    st.markdown(f"- :material/settings: {op}")

                st.download_button(
                    "Download Video Hasil Edit",
                    data=video_url,
                    file_name=filename,
                    mime="video/mp4",
                )
            elif res:
                st.error(res.get("detail", "Proses edit gagal."))