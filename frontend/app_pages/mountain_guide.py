import os
import sys

import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from api import post_json

st.header("AI Mountain & Hill Guide", anchor=False)
st.caption("Dapatkan informasi lengkap perizinan, rute transportasi, estimasi biaya, basecamp/titik awal, hingga latihan fisik untuk gunung dan bukit di seluruh dunia.")

# Form Input pencarian gunung/bukit
with st.container(border=True):
    col1, col2 = st.columns(2)
    with col1:
        mountain_name = st.text_input(
            "Gunung / Bukit Tujuan",
            placeholder="Contoh: Mount Fuji, Bukit Sikunir, Mount Kilimanjaro",
            help="AI akan melacak informasi gunung atau bukit di seluruh dunia"
        )
    with col2:
        current_location = st.text_input(
            "Lokasi Keberangkatan Anda",
            placeholder="Contoh: Jakarta, Surabaya, Tokyo",
            help="Digunakan untuk memetakan rute transportasi dan biaya"
        )
        
    st.write("**Preferensi Transportasi:**")
    transport_preference = st.segmented_control(
        "Preferensi Transportasi",
        options=["Darat", "Udara", "Campuran"],
        default="Campuran",
        label_visibility="collapsed"
    )

    submit = st.button("Cari Informasi Lengkap", type="primary")

if submit:
    if not mountain_name or not current_location:
        st.warning("Mohon isi nama gunung/bukit tujuan dan lokasi keberangkatan terlebih dahulu.", icon=":material/warning:")
    else:
        with st.spinner(f"AI sedang mencari dan merumuskan panduan lengkap untuk {mountain_name}..."):
            res = post_json("/mountain/guide", {
                "mountain_name": mountain_name,
                "current_location": current_location,
                "transport_preference": transport_preference
            })
        
        if res and res.get("success"):
            data = res.get("data", {})
            st.success(f"Panduan untuk {mountain_name} berhasil dibuat!", icon=":material/check_circle:")
            
            # 1. Basic Info
            basic = data.get("basic_info", {})
            st.subheader("💡 Informasi Dasar Gunung / Bukit", anchor=False)
            col_info1, col_info2, col_info3 = st.columns(3)
            with col_info1:
                st.metric("Ketinggian", basic.get("altitude", "N/A"))
            with col_info2:
                st.metric("Tingkat Kesulitan", basic.get("difficulty", "N/A"))
            with col_info3:
                st.metric("Waktu Terbaik", basic.get("best_time", "N/A"))
            
            st.markdown(f"**Lokasi Administratif:** {basic.get('location', 'N/A')}")
            
            # 2. Transportation & Rute
            st.write("---")
            st.subheader("✈️ Rute & Transportasi", anchor=False)
            trans = data.get("transportation", {})
            st.markdown(f"*{trans.get('recommendation', '')}*")
            
            for opt in trans.get("options", []):
                with st.container(border=True):
                    st.markdown(f"##### Moda: `{opt.get('mode', 'N/A')}`")
                    st.write(f"- **Rute Perjalanan:** {opt.get('route', 'N/A')}")
                    st.write(f"- **Estimasi Durasi:** {opt.get('duration', 'N/A')}")
                    st.write(f"- **Estimasi Biaya:** {opt.get('estimated_cost', 'N/A')}")

            # 3. Registration & Fee
            st.write("---")
            st.subheader("📝 Izin masuk & Biaya Registrasi", anchor=False)
            reg = data.get("registration", {})
            with st.container(border=True):
                st.markdown(f"**Prosedur Perizinan:**")
                st.write(reg.get("procedure", "N/A"))
                st.markdown(f"**Estimasi Biaya Tiket/Izin:**")
                st.write(reg.get("cost", "N/A"))

            # 4. Basecamp Facilities
            st.write("---")
            st.subheader("🏡 Logistik & Basecamp", anchor=False)
            bc = data.get("basecamp_facilities", {})
            col_bc1, col_bc2 = st.columns(2)
            with col_bc1:
                with st.container(border=True):
                    st.markdown("**Penginapan & Akomodasi:**")
                    st.write(bc.get("lodging", "N/A"))
            with col_bc2:
                with st.container(border=True):
                    st.markdown("**Makanan, Logistik & Air:**")
                    st.write(bc.get("food_water", "N/A"))

            # 5. Physical, Mental & Gear Preparation
            st.write("---")
            st.subheader("🏃 Persiapan Fisik & Perlengkapan", anchor=False)
            prep = data.get("preparation", {})
            with st.container(border=True):
                st.markdown("**Latihan Fisik:**")
                st.write(prep.get("physical", "N/A"))
                st.markdown("**Persiapan Mental & Tantangan Medan:**")
                st.write(prep.get("mental", "N/A"))
                
                st.markdown("**Daftar Perlengkapan Wajib:**")
                gears = prep.get("essential_gear", [])
                for g in gears:
                    st.markdown(f"- :material/check: {g}")

            # 6. Budget Estimation
            st.write("---")
            st.subheader("💰 Anggaran & Biaya", anchor=False)
            budget = data.get("budget_estimation", {})
            st.info(f"**Total Kasar Estimasi Anggaran:** {budget.get('total', 'N/A')}", icon=":material/payments:")
            if budget.get("notes"):
                st.markdown(f"*Catatan Anggaran:* {budget.get('notes')}")

        elif res:
            st.error(res.get("detail", "Gagal mendapatkan panduan gunung/bukit."))
