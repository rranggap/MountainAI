import os
import sys

import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from api import post_file

st.header("Video analyzer", anchor=False)
st.caption("Upload video pendakian untuk analisis AI lengkap")

uploaded = st.file_uploader(
    "Upload video",
    type=["mp4", "avi", "mov", "mkv", "webm"],
    label_visibility="collapsed",
    help="Maks 500 MB. Format: MP4, AVI, MOV, MKV, WEBM",
)

if uploaded:
    st.video(uploaded)

    if st.button("Analisis video", icon=":material/play_arrow:", type="primary"):
        with st.spinner("Menganalisis video... (bisa 1-5 menit)"):
            result = post_file("/video/analyze", uploaded)

        if result and result.get("success"):
            st.success("Analisis selesai!", icon=":material/check_circle:")

            metadata = result.get("metadata", {})
            vision = result.get("vision", {})
            analysis = result.get("analysis", {})
            objects = result.get("objects", {})
            frames = result.get("frames", {})
            ocr = result.get("ocr", {})

            # --- Scores ---
            st.subheader("Skor konten", anchor=False)
            s1, s2 = st.columns(2)
            hook = analysis.get("hook_score")
            fyp = analysis.get("fyp_score")
            s1.metric(
                "Hook score",
                f"{hook}/100" if hook is not None else "N/A",
                border=True,
                help="Skor analisis AI untuk kekuatan hook 3 detik pertama",
            )
            s2.metric(
                "FYP score",
                f"{fyp}/100" if fyp is not None else "N/A",
                border=True,
                help="Skor analisis AI untuk potensi viral/FYP",
            )

            # --- Detail Analisis Performa ---
            st.subheader("Analisis performa AI", anchor=False)
            with st.container(border=True):
                st.markdown(f"**Analisis Hook (2-3 Detik Pertama):** {analysis.get('hook_analysis_2_3s', 'Tidak tersedia.')}")
                st.markdown(f"**Daya Tarik Visual:** {analysis.get('visual_appeal', 'Tidak tersedia.')}")
                st.markdown(f"**Rekomendasi Pemotongan:** {analysis.get('trimming_recommendation', 'Tidak tersedia.')}")

            # --- Caption ---
            st.subheader("Caption AI", anchor=False)
            caption = analysis.get("caption", "")
            if caption:
                st.text_area(
                    "Caption",
                    caption,
                    height=120,
                    label_visibility="collapsed",
                )

            # --- Metadata ---
            st.subheader("Metadata video", anchor=False)
            with st.container(border=True):
                m1, m2, m3, m4 = st.columns(4)
                
                dur = float(metadata.get('duration', 0))
                if dur < 60: dur_str = f"{int(dur)} detik"
                elif dur < 3600: dur_str = f"{int(dur/60)} menit"
                else: dur_str = f"{int(dur/3600)} jam"
                m1.metric("Durasi", dur_str if dur > 0 else 'N/A')
                
                fps = metadata.get("fps", "N/A")
                m2.metric("FPS", int(float(fps)) if fps != 'N/A' else 'N/A')
                
                res = metadata.get("resolution", "N/A")
                m3.metric("Resolusi", res.split('(')[0].strip() if '(' in res else res)
                
                size = metadata.get("file_size", "N/A")
                m4.metric("Ukuran", size.replace(" ", ""))

            # --- Vision ---
            if vision:
                st.subheader("Analisis visual", anchor=False)
                with st.container(border=True):
                    scene = vision.get("scene_description", "")
                    if scene:
                        st.write(scene)
                    colors = vision.get("dominant_colors", [])
                    if colors:
                        st.write("**Warna dominan:**", ", ".join(str(c) for c in colors))
                    mood = vision.get("mood", "")
                    if mood:
                        st.write(f"**Mood:** {mood}")

            # --- Thumbnail & Frames ---
            thumb = frames.get("thumbnail") if isinstance(frames, dict) else None
            frame_list = frames.get("frames", []) if isinstance(frames, dict) else []

            if thumb or frame_list:
                st.subheader("Frame & thumbnail", anchor=False)

            if thumb:
                st.image(thumb, caption="Thumbnail terbaik")

            if frame_list:
                grid = st.columns(4)
                for i, f in enumerate(frame_list[:8]):
                    fpath = f.get("frame") if isinstance(f, dict) else f
                    with grid[i % 4]:
                        if fpath and os.path.exists(fpath):
                            st.image(fpath)
                        else:
                            st.caption(":material/broken_image: Frame tidak ditemukan")

            # --- Objects ---
            obj_summary = objects.get("summary", {})
            if obj_summary:
                st.subheader("Objek terdeteksi", anchor=False)
                with st.container(border=True):
                    for name, count in obj_summary.items():
                        st.write(f"- **{name}**: {count}")

            # --- OCR ---
            subtitle = ocr.get("summary", [])
            if subtitle:
                st.subheader("Teks/subtitle terdeteksi", anchor=False)
                with st.container(border=True):
                    for txt in subtitle:
                        st.write(f"- {txt}")

            # --- Recommendations ---
            recs = result.get("recommendation", {}).get("recommendations", [])
            if recs:
                st.subheader("Rekomendasi", anchor=False)
                for r in recs:
                    st.success(r, icon=":material/lightbulb:")

        elif result:
            st.error(result.get("detail", "Analisis gagal."))