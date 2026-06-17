import streamlit as st
import pandas as pd
import os
import sqlite3

# 1. KONFIGURASI HALAMAN
st.set_page_config(
    page_title="FishSim PPN Brondong", 
    page_icon="⚓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. SUNTIK CSS UNTUK FONT POPPINS & DESIGN CUSTOM
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"], .stMarkdown {
        font-family: 'Poppins', sans-serif !important;
    }
    
    /* Style untuk Header ber-Background Gambar Laut Premium */
    .header-container {
        background-image: linear-gradient(rgba(30, 58, 138, 0.75), rgba(30, 58, 138, 0.85)), url("https://images.unsplash.com/photo-1518837695005-2083093ee35b?auto=format&fit=crop&w=1200&q=80");
        background-size: cover;
        background-position: center;
        padding: 50px;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 25px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    
    /* Style untuk Card / Kotak Parameter */
    .custom-card {
        background-color: #F8FAFC;
        padding: 25px;
        border-radius: 12px;
        border-left: 5px solid #1E3A8A;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        margin-bottom: 20px;
    }
    </style>
""", unsafe_allow_html=True)

# Path File Utama
DATA_PATH = "data/datakapal_janmara.csv" 

# 3. SIDEBAR NAVIGASI DENGAN FOTO
with st.sidebar:
    if os.path.exists("assets/sidebar_logo.jpeg"):
        st.image("assets/sidebar_logo.jpeg", use_container_width=True)
    elif os.path.exists("assets/sidebar_logo.jpg"):
        st.image("assets/sidebar_logo.jpg", use_container_width=True)
        
    st.markdown("<h2 style='text-align: center; color: #1E3A8A; margin-top: 10px;'>⚓ Navigasi Sistem</h2>", unsafe_allow_html=True)
    menu = st.radio("Pilih Menu:", ["⚙️ Data Pipeline & ETL", "📊 Dashboard & Simulator"], label_visibility="collapsed")
    st.markdown("---")
    st.markdown("<p style='text-align: center; color: gray; font-size: 12px;'>Proyek Konversi Magang S6<br>Data Science UPNV Jatim</p>", unsafe_allow_html=True)

# --- MENU 1: DATA PIPELINE & ETL ---
if menu == "⚙️ Data Pipeline & ETL":
    # JUDUL UTAMA SUDAH MASUK KE DALAM HEADER KOTAK BIRU
    st.markdown("""
        <div class="header-container">
            <h1 style='margin-bottom: 5px; font-weight: 700; font-size: 32px;'>⚓ Smart Fisheries Production AI Pipeline & Deployment System</h1>
            <p style='font-size: 18px; opacity: 0.9; margin-top: 0px; font-weight: 400;'>Pelabuhan Perikanan Nusantara (PPN) Brondong</p>
            <div style='border-top: 2px solid rgba(255,255,255,0.3); width: 80px; margin: 15px auto;'></div>
            <h3 style='margin-top: 0px; font-weight: 600; font-size: 22px; color: #6EE7B7;'>⚙️ Data Pipeline & ETL Management</h3>
        </div>
    """, unsafe_allow_html=True)
    
    st.write("Fitur ini digunakan untuk mengekstrak data mentah bulanan, membersihkan nilai kosong/spasi, dan menambahkannya ke Database SQL.")
    st.markdown("---")
    
    uploaded_file = st.file_uploader("📂 Upload File Data Kapal Baru (.csv)", type=["csv"])
    
    if uploaded_file is not None:
        st.success(f"File '{uploaded_file.name}' sukses di-upload!")
        
        if st.button("🚀 Jalankan Proses ETL & Simpan ke Database", use_container_width=True):
            with st.spinner("Sedang memproses, membersihkan, dan mentransfer data ke SQL..."):
                try:
                    df = pd.read_csv(uploaded_file, sep=';', on_bad_lines='skip')
                    
                    # TRANSFORM
                    for col in [' Volume Ikan ', ' Nilai Produksi ', ' Harga Ikan ']:
                        if col in df.columns:
                            df[col] = df[col].astype(str).str.strip()
                            df[col] = df[col].replace('-', '0')
                            df[col] = df[col].str.replace('.', '', regex=False)
                            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
                    
                    df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
                    df.columns = df.columns.str.strip()
                    
                    # LOAD TO SQLITE
                    conn = sqlite3.connect("data/database_brondong.db")
                    df.to_sql("pendaratan_kapal", conn, if_exists="append", index=False)
                    conn.close()
                    
                    # Update CSV Gabungan Utama
                    conn = sqlite3.connect("data/database_brondong.db")
                    df_all = pd.read_sql("SELECT * FROM pendaratan_kapal", conn)
                    conn.close()
                    df_all.to_csv("data/data_clean_pelabuhan.csv", index=False)
                    
                    st.success(f"🎉 ETL Sukses! Total data terakumulasi di database: {len(df_all):,} baris.")
                    st.markdown("### 📋 Pratinjau Data yang Baru Dimasukkan:")
                    st.dataframe(df.head(), use_container_width=True)
                    
                except Exception as e:
                    st.error(f"Terjadi kesalahan: {e}")
    else:
        st.info("💡 Silakan drag & drop file data kapal pelabuhan (.csv) di atas untuk memulai.")

# --- MENU 2: DASHBOARD & SIMULATOR ---
elif menu == "📊 Dashboard & Simulator":
    # JUDUL UTAMA SUDAH MASUK KE DALAM HEADER KOTAK BIRU
    st.markdown("""
        <div class="header-container">
            <h1 style='margin-bottom: 5px; font-weight: 700; font-size: 32px;'>⚓ Smart Fisheries Production AI Pipeline & Deployment System</h1>
            <p style='font-size: 18px; opacity: 0.9; margin-top: 0px; font-weight: 400;'>Pelabuhan Perikanan Nusantara (PPN) Brondong</p>
            <div style='border-top: 2px solid rgba(255,255,255,0.3); width: 80px; margin: 15px auto;'></div>
            <h3 style='margin-top: 0px; font-weight: 600; font-size: 22px; color: #6EE7B7;'>📊 Dashboard Analisis & Simulator Dampak</h3>
        </div>
    """, unsafe_allow_html=True)
    
    if os.path.exists("data/data_clean_pelabuhan.csv"):
        df_clean = pd.read_csv("data/data_clean_pelabuhan.csv")
        
        # =========================================================
        # FILTER INTERAKTIF (HANYA ALAT TANGKAP)
        # =========================================================
        st.markdown("### 🔍 Filter Analisis Alat Tangkap")
        list_alat = ["Semua Alat Tangkap"] + sorted(df_clean['Alat Tangkap'].dropna().unique().tolist())
        pilihan_alat = st.selectbox("Pilih Jenis Alat Tangkap Kapal untuk Analisis Spesifik:", list_alat)
            
        # Terapkan Filter
        df_filtered = df_clean.copy()
        if pilihan_alat != "Semua Alat Tangkap":
            df_filtered = df_filtered[df_filtered['Alat Tangkap'] == pilihan_alat]
            
        st.markdown("---")
        
        # =========================================================
        # FITUR SIMULATOR
        # =========================================================
        rata_tangkapan_per_hari = df_filtered['Volume Ikan'].mean() if len(df_filtered) > 0 else 0
        rata_nilai_prod_per_hari = df_filtered['Nilai Produksi'].mean() if len(df_filtered) > 0 else 0
        
        klm1, klm2 = st.columns([2, 3])
        
        with klm1:
            st.markdown('<div class="custom-card">', unsafe_allow_html=True)
            st.markdown("#### 🎛️ Simulator Dampak Operasional")
            hari_oper = st.slider("Atur Rencana Jumlah Hari Operasi Kapal:", 1, 15, 6)
            st.markdown("<small style='color:gray;'>*Kalkulasi otomatis berubah mendeteksi Alat Tangkap pilihanmu</small>", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
        with klm2:
            estimasi_tangkapan = hari_oper * rata_tangkapan_per_hari
            estimasi_pendapatan = hari_oper * rata_nilai_prod_per_hari
            
            st.markdown('<div style="padding-top: 10px;"></div>', unsafe_allow_html=True)
            sub_col1, sub_col2 = st.columns(2)
            sub_col1.metric(label="🐟 Estimasi Total Hasil Tangkapan", value=f"{estimasi_tangkapan:,.2f} Kg")
            sub_col2.metric(label="💰 Estimasi Total Nilai Produksi", value=f"Rp {estimasi_pendapatan:,.0f}")
            
        st.markdown("---")
        
        # =========================================================
        # VISUALISASI GRAFIK UTAMA (FULL WIDTH)
        # =========================================================
        st.markdown("#### 📈 Top 5 Jenis Ikan Tertangkap (Berdasarkan Volume)")
        if len(df_filtered) > 0:
            top_ikan = df_filtered.groupby('Nama Ikan')['Volume Ikan'].sum().sort_values(ascending=False).head(5)
            st.bar_chart(top_ikan, color="#1E3A8A", use_container_width=True)
        else:
            st.warning("Data tidak tersedia untuk kombinasi filter ini.")
            
        st.markdown("---")
        
        # =========================================================
        # TABEL RINGKASAN
        # =========================================================
        st.markdown("#### 🏆 Tabel Ringkasan: Top 5 Kapal Penyumbang Produksi Terbesar")
        if len(df_filtered) > 0:
            summary_kapal = df_filtered.groupby('Nama Kapal').agg(
                Frekuensi_Melaut=('No.', 'count'),
                Total_Volume_Kg=('Volume Ikan', 'sum'),
                Total_Nilai_Rp=('Nilai Produksi', 'sum')
            ).sort_values(by='Total_Nilai_Rp', ascending=False).head(5)
            
            summary_kapal['Total_Volume_Kg'] = summary_kapal['Total_Volume_Kg'].map('{:,.2f} Kg'.format)
            summary_kapal['Total_Nilai_Rp'] = summary_kapal['Total_Nilai_Rp'].map('Rp {:,.0f}'.format)
            
            st.table(summary_kapal)
        else:
            st.caption("Data kosong.")
            
    else:
        st.info("💡 Database belum tersedia. Silakan jalankan ETL di Menu 1 terlebih dahulu.")