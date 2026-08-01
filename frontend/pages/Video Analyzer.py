import streamlit as st
import requests
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from components.uploader import render_uploader
from components.metadata_card import render_metadata
from components.vision_card import render_vision
from components.object_card import render_objects
from components.score_card import render_score

st.title("Video Analyzer")

uploaded_file = render_uploader()

provider = st.sidebar.selectbox("AI Provider", ["ollama", "gemini", "openrouter"], index=0)

if uploaded_file:
    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
    if st.button("Analyze"):
        with st.spinner("Menganalisis..."):
            response = requests.post(
                "http://127.0.0.1:8000/video/analyze", 
                files=files, 
                params={"provider": provider},
        timeout=1200
    )
            if response.status_code == 200:
                result = response.json()
                metadata = result.get("metadata", {})
                vision = result.get("vision", {})
                analysis = result.get("analysis", {})
                objects = result.get("objects", {})
                ocr = result.get("ocr", {})
                recommendation = result.get("recommendation", {})
                frames = result.get("frames", {})

                render_metadata(metadata)
                
                st.subheader("🤖 AI Caption")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric("Hook Score", analysis.get("hook_score", 0))

                with col2:
                    st.metric("FYP Score", analysis.get("fyp_score", 0))

                st.text_area(
                    "Caption",
                    analysis.get("caption", ""),
                    height=150
                )
                
                st.write(f"Durasi: {metadata.get('duration', 'N/A')}s")
                st.write(f"FPS: {metadata.get('fps', 'N/A')}")
                st.write(f"Resolusi: {metadata.get('resolution', 'N/A')}")
                
                render_vision(vision)
                
                st.subheader("💡 AI Recommendation")

                rec = result.get("recommendation", {})
                for item in rec.get("recommendations", []):
                    st.success(item)
                
                st.divider()
                
                st.subheader("🖼 Thumbnail")
                thumb = frames.get("thumbnail")
                if thumb:
                    st.image(thumb)
                
                imgs = frames.get("frames", [])
                if imgs:
                    st.subheader("🎞 Frame Extraction")
                    cols = st.columns(4)
                    for i, img_data in enumerate(imgs[:8]):
                        with cols[i % 4]:
                            img_path = img_data.get("frame") if isinstance(img_data, dict) else img_data
                            if img_path and os.path.exists(img_path):
                                st.image(img_path)
                            else:
                                st.warning("Frame tidak ditemukan")
                
                render_objects(objects.get("summary", {}))
                
                st.subheader("📝 Subtitle")
                summary = ocr.get("summary", [])
                if summary:
                    for txt in summary:
                        st.write("•", txt)
                else:
                    st.info("Tidak ada subtitle terdeteksi.")
            else:
                st.error("Gagal")