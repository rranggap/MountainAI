import streamlit as st

st.title("Caption AI")
prompt = st.text_area("Prompt")
if st.button("Generate Caption"):
    st.write("↓")
    st.write("5 Variasi:")
    for i in range(1, 6):
        st.radio(f"Variasi {i}", [f"Caption {i} hasil AI"], key=f"var_{i}")
    if st.button("Simpan"):
        st.success("Caption disimpan!")