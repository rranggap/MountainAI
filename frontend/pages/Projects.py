import streamlit as st

st.title("Projects")
project_name = st.text_input("Nama Proyek", "Gunung Sindoro")
st.subheader(project_name)
st.write("**Status**: Editing")

col1, col2 = st.columns(2)
with col1:
    st.write("Video: ✔")
    st.write("Caption: ✔")
    st.write("Thumbnail: ✔")
with col2:
    st.write("Hook: ✔")
    st.write("Hashtag: ✔")
    st.metric("FYP Score", "82")