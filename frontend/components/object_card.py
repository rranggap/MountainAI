import streamlit as st

def render_objects(objects):
    st.subheader("🎯 Object Detection")
    if objects:
        cols = st.columns(2)
        for i, (obj, data) in enumerate(objects.items()):
            count = data.get("count", 0) if isinstance(data, dict) else data
            cols[i % 2].metric(obj.title(), count)
    else:
        st.info("Tidak ada objek yang terdeteksi.")