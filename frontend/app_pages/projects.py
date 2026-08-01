import os
import sys

import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from api import get, post_json

st.header("Projects", anchor=False)
st.caption("Kelola proyek konten pendakian MountainAI Anda")

tab_list, tab_create = st.tabs([
    ":material/folder: Daftar proyek",
    ":material/create_new_folder: Buat proyek baru",
])

# ── Tab 1: Project List ──
with tab_list:
    if st.button("Refresh proyek", icon=":material/refresh:"):
        st.cache_data.clear()

    @st.cache_data(ttl=60)
    def load_projects():
        return get("/api/projects")

    projects = load_projects()

    if projects:
        project_list = projects.get("projects", projects) if isinstance(projects, dict) else projects

        if isinstance(project_list, list) and project_list:
            for p in project_list:
                with st.container(border=True):
                    name = p.get("name", "N/A")
                    st.subheader(name, anchor=False)
                    desc = p.get("description", "")
                    if desc:
                        st.write(desc)
                    status = p.get("status", "")
                    if status:
                        st.badge(status, color="blue")
        elif isinstance(project_list, dict):
            st.json(project_list)
        else:
            st.info("Belum ada proyek.", icon=":material/info:")
    else:
        st.info("Belum ada proyek.", icon=":material/info:")

# ── Tab 2: Create Project ──
with tab_create:
    with st.form("create_project_form"):
        name = st.text_input("Nama proyek", placeholder="Contoh: Ekspedisi Semeru 2026")
        description = st.text_area("Deskripsi proyek", placeholder="Deskripsi singkat...")
        status = st.selectbox("Status", ["Planning", "Production", "Editing", "Completed"])

        submitted = st.form_submit_button("Buat proyek", icon=":material/save:", type="primary")

    if submitted:
        if not name:
            st.warning("Nama proyek wajib diisi.")
        else:
            with st.spinner("Membuat proyek baru..."):
                res = post_json("/api/projects", {
                    "name": name,
                    "description": description,
                    "status": status,
                })
            if res:
                st.success("Proyek berhasil dibuat!", icon=":material/check_circle:")
                st.cache_data.clear()