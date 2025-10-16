import streamlit as st
import pandas as pd
import numpy as np
import os
import plotly.express as px
import base64

# ===============================
# 🔹 Konfigurasi Halaman
# ===============================
st.set_page_config(page_title="Dashboard Iklim Harian", layout="wide")

# ===============================
# 🔹 Inisialisasi session_state
# ===============================
if "page" not in st.session_state:
    st.session_state.page = "splash"  # splash → pilih_kota → dashboard
if "selected_provinsi" not in st.session_state:
    st.session_state.selected_provinsi = "Sulawesi Tengah"
if "selected_kota" not in st.session_state:
    st.session_state.selected_kota = None
if "selected_bulan" not in st.session_state:
    st.session_state.selected_bulan = None


# ===============================
# 🔹 Fungsi: set background dari file lokal
# ===============================
def set_bg_local(image_file):
    """Mengatur background Streamlit agar gambar memenuhi seluruh layar."""
    if not os.path.exists(image_file):
        st.error(f"❌ File gambar '{image_file}' tidak ditemukan di folder proyek.")
        return

    with open(image_file, "rb") as file:
        data = file.read()
    encoded = base64.b64encode(data).decode()

    page_bg_img = f"""
    <style>
    .stApp {{
        background: url("data:image/jpg;base64,{encoded}") no-repeat center center fixed;
        background-size: cover; /* 🔹 memastikan gambar memenuhi seluruh layar */
        height: 100vh;
        width: 100vw;
        overflow: hidden;
    }}

    /* agar container Streamlit transparan di atas gambar */
    .block-container {{
        background-color: rgba(255, 255, 255, 0.0) !important;
        padding-top: 0;
    }}
    </style>
    """
    st.markdown(page_bg_img, unsafe_allow_html=True)

# ===============================
# 🔹 Persiapan Data
# ===============================
file_path = "Data_Iklim1.xlsx"
if not os.path.exists(file_path):
    st.error(f"❌ File '{file_path}' tidak ditemukan. Pastikan file Excel disimpan di folder projek.")
    st.stop()

xls = pd.ExcelFile(file_path)
sheets = xls.sheet_names

data_list = []
for sheet in sheets:
    df = pd.read_excel(file_path, sheet_name=sheet, skiprows=0)
    df.columns = df.columns.str.strip()
    if "TANGGAL" in df.columns:
        df["TANGGAL"] = pd.to_datetime(df["TANGGAL"], errors="coerce", dayfirst=True)
        df = df.dropna(subset=["TANGGAL"])
        df["Kota"] = sheet
        df["Provinsi"] = "Sulawesi Tengah"
        df["Bulan"] = df["TANGGAL"].dt.month_name()
        data_list.append(df)

if not data_list:
    st.error("Tidak ada sheet dengan kolom 'TANGGAL' ditemukan dalam file.")
    st.stop()

df_all = pd.concat(data_list, ignore_index=True)
expected_cols = ["Temperatur_Rata-rata(°C)", "Kelembapan_Rata-rata(%)", "Kecepatan_Angin_Rata-rata(m/s)"]
missing_cols = [c for c in expected_cols if c not in df_all.columns]
if missing_cols:
    st.warning(f"Beberapa kolom tidak ditemukan: {missing_cols}")


# ===============================
# 🔹 Halaman SPLASH
# ===============================
if st.session_state.page == "splash":
    set_bg_local("background.jpg")  # 🖼️ gunakan gambar dari file lokal

    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Lora:wght@600&family=Poppins:wght@400;600&display=swap');

        .splash-container {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 70vh;
            text-align: center;
        }
        .splash-box {
            background-color: rgba(255, 255, 255, 0.88);
            padding: 40px 100px;
            border-radius: 20px;
            box-shadow: 0 6px 25px rgba(0, 0, 0, 0.25);
            max-width: 1000px;
            font-family: 'Roboto', sans-serif;
        }
        h1 {
            font-family: 'Poppins', serif;
            font-size: 2.5em;
            color: #2c3e50;
        }
        p {
            font-size: 24px;
            color: #34495e;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="splash-container">
            <div class="splash-box">
                <h1>🌤 Dashboard Pemantauan Kondisi Iklim Harian di Provinsi Sulawesi Tengah Tahun 2024 🌤
                         </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("Masuk Pilih Kabupaten/Kota ➡️ ", use_container_width=True):
            st.session_state.page = "pilih_kota"
            st.rerun()

# ===============================
# 🔹 Halaman PILIH KOTA (Rapi)
# ===============================
elif st.session_state.page == "pilih_kota":
    set_bg_local("background.jpg")  # Background

    st.markdown(
        """
        <style>
        .dashboard-box {
            background-color: rgba(255, 255, 255, 0.85); 
            padding: 25px 40px; 
            border-radius: 15px; 
            box-shadow: 0 6px 20px rgba(0,0,0,0.25);
            margin-bottom: 25px;
        }
        .dashboard-title {
            font-size: 2em; 
            font-weight: 600; 
            color: #2c3e50;
            text-align: center;
        }
        .select-label {
            font-weight: 500;
            font-size: 1.1em;
            color: #2c3e50;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # Judul Halaman
    st.markdown(f"""
        <div class="dashboard-box">
            <div class="dashboard-title">🏙 Pilih Kota dan Bulan di {st.session_state.selected_provinsi}</div>
        </div>
    """, unsafe_allow_html=True)

    # Pilihan Kota dan Bulan
    kota_list = sorted(df_all["Kota"].unique())
    kota = st.selectbox("Pilih Kota:", kota_list)
    bulan = st.selectbox("Pilih Bulan:", sorted(df_all["Bulan"].unique()))

    # Tombol navigasi
    col1, col2 = st.columns(2)
    with col1:
        if st.button("⬅️ Kembali ke Halaman Awal", use_container_width=True):
            st.session_state.page = "splash"
            st.rerun()
    with col2:
        if st.button("Lihat Dashboard ➡️", use_container_width=True):
            st.session_state.selected_kota = kota
            st.session_state.selected_bulan = bulan
            st.session_state.page = "dashboard"
            st.rerun()


# ===============================
# 🔹 Halaman DASHBOARD (Rapi)
# ===============================
elif st.session_state.page == "dashboard":
    set_bg_local("background.jpg")  # Background

    kota = st.session_state.selected_kota
    bulan = st.session_state.selected_bulan
    filtered = df_all[(df_all["Kota"] == kota) & (df_all["Bulan"] == bulan)].copy()

    if filtered.empty:
        st.warning("Tidak ada data untuk kombinasi Kota & Bulan yang dipilih.")
    else:
        # ===== CSS Styling =====
        st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600&family=Playfair+Display:wght@600&display=swap');

        .dashboard-box {
            background-color: rgba(255, 255, 255, 0.92);
            padding: 30px 40px;
            border-radius: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.25);
            margin-bottom: 30px;
            font-family: 'Poppins', sans-serif;
        }

        .dashboard-title {
            font-family: 'Playfair Display', serif;
            font-size: 2.2em;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 20px;
            text-align: center;
        }

        .section-title {
            font-family: 'Playfair Display', serif;
            font-size: 1.6em;
            font-weight: 600;
            color: #34495e;
            margin-bottom: 15px;
        }

        .stDataFrame div.row_heading, .stDataFrame div.column_heading {
            font-family: 'Poppins', sans-serif;
        }

        .metric-text {
            font-family: 'Poppins', sans-serif;
            font-size: 1.1em;
        }
        </style>
        """, unsafe_allow_html=True)

        # ===== Judul Dashboard =====
        st.markdown(f"""
        <div class="dashboard-box">
            <div class="dashboard-title">🌤 Dashboard Iklim Harian - {kota} ({bulan})</div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("⬅️ Kembali ke Pilihan Kota", use_container_width=True):
            st.session_state.page = "pilih_kota"
            st.rerun()

        # ===== Data Asli =====
        st.markdown("""
        <div class="dashboard-box">
            <div class="section-title">📅 Data Asli</div>
        </div>
        """, unsafe_allow_html=True)

        display_cols = ["TANGGAL"] + [c for c in expected_cols if c in filtered.columns]
        st.dataframe(filtered[display_cols], use_container_width=True)

        # ===== Grafik Tren Harian =====
        st.markdown("""
        <div class="dashboard-box">
            <div class="section-title">📈 Grafik Tren Harian</div>
        </div>
        """, unsafe_allow_html=True)

        df_plot = filtered.set_index("TANGGAL")[expected_cols].dropna(how="all")
        if not df_plot.empty:
            import plotly.express as px
            fig = px.line(
                df_plot,
                x=df_plot.index,
                y=df_plot.columns,
                labels={'value':'Nilai','TANGGAL':'Tanggal'},
                title='Tren Harian Variabel Iklim',
                template='plotly_white'
            )
            fig.update_layout(
                title_font_family="Playfair Display",
                title_font_size=20,
                legend_title_font_family="Poppins",
                legend_title_font_size=14,
                legend_font_family="Poppins",
                legend_font_size=12,
                font_family="Poppins",
                font_size=12,
                plot_bgcolor='rgba(0,0,0,0)'
            )
            st.plotly_chart(fig, use_container_width=True)

        # ===== Statistik Rata-rata =====
        st.markdown("""
        <div class="dashboard-box">
            <div class="section-title">📊 Statistik Rata-rata Bulanan</div>
        </div>
        """, unsafe_allow_html=True)

        def safe_mean(col):
            return f"{filtered[col].dropna().mean():.2f}" if col in filtered.columns and filtered[col].dropna().size > 0 else "N/A"

        col1, col2, col3 = st.columns(3)
        col1.metric("🌡 Suhu Rata-rata (°C)", safe_mean("Temperatur_Rata-rata(°C)"))
        col2.metric("💧 Kelembapan Rata-rata (%)", safe_mean("Kelembapan_Rata-rata(%)"))
        col3.metric("🌬 Kecepatan Angin (m/s)", safe_mean("Kecepatan_Angin_Rata-rata(m/s)"))

        # ===== Simulasi Statistik =====
        st.markdown("""
        <div class="dashboard-box">
            <div class="section-title">🧮 Simulasi Statistik</div>
        </div>
        """, unsafe_allow_html=True)

        available_vars = [c for c in expected_cols if c in filtered.columns]
        if available_vars:
            variabel = st.selectbox("Pilih Variabel:", available_vars)
            n_sim = st.number_input("Jumlah simulasi", 100, 10000, 1000, step=100)
            k_sample = st.number_input("Ukuran sampel (k)", 2, 500, 30)
            seed = st.number_input("Random seed (0=acak)", 0, 9999, 0)
            if seed != 0:
                np.random.seed(int(seed))
            data_values = filtered[variabel].dropna().values
            if len(data_values) > 0:
                clt_means = [np.mean(np.random.choice(data_values, size=int(k_sample), replace=True)) for _ in range(int(n_sim))]
                st.plotly_chart(px.histogram(clt_means, nbins=30, title="Distribusi CLT", template='plotly_white'), use_container_width=True)
        else:
            st.info("Tidak ada variabel numerik untuk simulasi.")

        # ===== Peta Lokasi =====
        st.markdown("""
        <div class="dashboard-box">
            <div class="section-title">🗺 Peta Lokasi Pengamatan</div>
        </div>
        """, unsafe_allow_html=True)

        lokasi = {
            "Palu": (-0.915, 119.880),
            "Toli-Toli": (1.036, 120.820),
            "Poso": (-1.394, 120.755),
            "Banggai": (-0.946, 122.793),
        }
        if kota in lokasi:
            lat, lon = lokasi[kota]
            st.map(pd.DataFrame({'lat':[lat],'lon':[lon]}))
        else:
            st.warning("Lokasi kota tidak ditemukan.")

        # ===== Kesimpulan =====
        st.markdown(f"""
        <div class="dashboard-box">
            <div class="section-title">🧭 Kesimpulan</div>
            <p>Berdasarkan data <b>{kota}</b> bulan <b>{bulan}</b>:</p>
            <ul>
                <li>🌡 Suhu rata-rata: <b>{safe_mean('Temperatur_Rata-rata(°C)')}°C</b></li>
                <li>💧 Kelembapan rata-rata: <b>{safe_mean('Kelembapan_Rata-rata(%)')}%</b></li>
                <li>🌬 Kecepatan angin rata-rata: <b>{safe_mean('Kecepatan_Angin_Rata-rata(m/s)')} m/s</b></li>
            </ul>
            <p>Visualisasi ini membantu memahami pola iklim harian dan membandingkan antar kota secara interaktif.</p>
        </div>
        """, unsafe_allow_html=True)
