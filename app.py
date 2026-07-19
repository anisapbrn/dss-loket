import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import joblib
import numpy as np
import holidays
from streamlit_option_menu import option_menu

st.set_page_config(page_title="Dashboard Prediksi", page_icon="📊", layout="wide")
st.markdown("""
    <style>
        .block-container {
            padding-top: 2rem;
        }
    </style>
""", unsafe_allow_html=True)

NAVY      = "#004280"
BLUE      = "#1f77b4"
BG        = "#f4f7fb"
TEXT      = "#1f2d3d"
MUTED     = "#5b6b7b"

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
    }}
    .stApp {{
        background-color: {BG};
    }}
    [data-testid="stSidebar"] {{
        background-color: {NAVY} !important;
    }}
    [data-testid="stSidebar"] > div:first-child {{
        background: transparent !important;
    }}
    [data-testid="stSidebar"] * {{
        color: #eaf2f8;
    }}
    [data-testid="stSidebarUserContent"] {{
        padding-top: 0rem !important; 
    }}
    [data-testid="stSidebarNav"] {{
        display: none !important;
    }}
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"] {{
        opacity: 1 !important;
        visibility: visible !important;
        display: flex !important;
        z-index: 999999 !important;
        transition: none !important;
    }}
    [data-testid="stSidebarCollapsedControl"] svg,
    [data-testid="collapsedControl"] svg {{
        color: {NAVY} !important;
        fill: {NAVY} !important;
    }}
    [data-testid="stSidebarCollapseButton"] {{
        opacity: 1 !important;
        visibility: visible !important;
        transition: none !important;
    }}
    [data-testid="stSidebarCollapseButton"] svg {{
        color: #eaf2f8 !important;
        fill: #eaf2f8 !important;
    }}
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    [data-testid="stHeader"] {{
        background: transparent !important;
    }}
    h1, h2, h3, h4 {{
        font-family: 'Poppins', sans-serif;
        color: {NAVY};
    }}
    .metric-card {{
        background: #ffffff;
        border-radius: 16px;
        padding: 18px 20px;
        border: 1px solid #e6edf5;
        box-shadow: 0 6px 18px rgba(18, 48, 71, 0.06);
        transition: transform .2s ease, box-shadow .2s ease;
        height: 100%;
    }}
    .metric-card:hover {{
        transform: translateY(-4px);
        box-shadow: 0 12px 28px rgba(18, 48, 71, 0.12);
    }}
    .metric-label {{
        font-size: 13px;
        color: {MUTED};
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: .4px;
        margin-bottom: 6px;
    }}
    .metric-value {{
        font-family: 'Poppins', sans-serif;
        font-size: 26px;
        font-weight: 700;
        color: {NAVY};
    }}
    .stTabs [data-baseweb="tab-list"] {{
        gap: 4px;
        background: #f4f7fb;
        padding: 6px;
        border-radius: 12px;
        display: inline-flex;
    }}
    .stTabs [data-baseweb="tab"] {{
        background: transparent;
        border-radius: 8px;
        padding: 8px 20px;
        font-weight: 600;
        color: {MUTED};
    }}
    .stTabs [aria-selected="true"] {{
        background: #f4f7fb !important;
        color: {NAVY} !important;
    }}
    div[data-testid="stTabs"] {{
        margin-top: -0.3rem; /* <--- Ini yang bikin jaraknya merapat ke atas */
    }}
    .stButton>button {{
        border-radius: 10px;
        font-weight: 600;
        padding: 10px 20px;
    }}
    [data-testid="stTable"], [data-testid="stDataFrame"] {{
        border-radius: 12px;
        overflow: hidden;
    }}
    div[data-testid="stPlotlyChart"]{{
        background: #ffffff;
        border: 1px solid #e6edf5;
        border-radius:16px;
        overflow:hidden;
        box-shadow:0 6px 18px rgba(18,48,71,.06);
    }}
    [data-testid="stForm"] {{
        background: #ffffff;
        border-radius: 16px;
        padding: 24px;
        border: 1px solid #e6edf5;
        box-shadow: 0 6px 18px rgba(18, 48, 71, 0.06);
    }}
</style>
""", unsafe_allow_html=True)

def style_chart(fig, height=380):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=30, r=30, t=25, b=50), 
        font=dict(family="Inter, sans-serif", color=TEXT, size=13),
        title_font=dict(family="Poppins, sans-serif", size=17, color=NAVY),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor="#ffffff", 
        paper_bgcolor="#ffffff", 
        hoverlabel=dict(bgcolor="#ffffff", font_size=12, font_family="Inter"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#9fb8cc", 
                     title_text="Tanggal",
                     title_font=dict(family="Poppins, sans-serif", color=MUTED, size=14),
                     tickfont=dict(color=MUTED, size=12))
    fig.update_yaxes(gridcolor="#dbe6f0", zeroline=False, linecolor="#9fb8cc", 
                     title_font=dict(family="Poppins, sans-serif", color=MUTED, size=14),
                     tickfont=dict(color=MUTED, size=12))
    return fig

def buat_banner(judul, deskripsi, ikon="📊"):
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, {NAVY} 20%, #3583CC 80%);
        padding: 30px 34px; border-radius: 18px; color: white;
        margin-bottom: 22px; box-shadow: 0 8px 24px rgba(0, 66, 128, 0.15);
        position: relative; overflow: hidden;">
        <div style="position:absolute; right:-20px; top:-30px; font-size:120px; opacity:.15;">{ikon}</div>
        <h2 style="color:white; margin:0 0 8px 0; font-family:'Poppins',sans-serif;">{judul}</h2>
        <p style="margin:0; font-size:15.5px; line-height:1.55; color:#e8f4fd;">{deskripsi}</p>
    </div>
    """, unsafe_allow_html=True)

def buat_card(judul_card, isi_card):
    st.markdown(f"""
    <div style="
        background:#ffffff; padding:22px 24px; border-radius:14px;
        border:1px solid #e6edf5; border-left:5px solid {BLUE};
        box-shadow:0 4px 14px rgba(18,48,71,.05); margin-bottom:22px;">
        <h4 style="color:{NAVY}; margin:0 0 6px 0;">{judul_card}</h4>
        <p style="margin:0; color:{MUTED}; line-height:1.55; font-size:14.5px;">{isi_card}</p>
    </div>
    """, unsafe_allow_html=True)

def metric_card(label, value):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)

def section_title(teks, ikon=""):
    st.markdown(f"<h3 style='margin:5px 0 3px 0;'>{ikon} {teks}</h3>", unsafe_allow_html=True)

def kpi_card(label, value, sub=""):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        {f'<div style="color:{MUTED};font-size:12.5px;margin-top:6px;font-weight:500;">{sub}</div>' if sub else ''}
    </div>
    """, unsafe_allow_html=True)

FITUR = ['tahun', 'bulan', 'tanggal', 'hari', 'akhir_pekan',
         'awal_bulan', 'akhir_bulan', 'minggu_ke', 'hari_libur',
         'lag_1', 'lag_7', 'lag_14', 'lag_21', 'lag_28']


with st.sidebar:
    pilihan = option_menu(
        menu_title=None,
        options=["Prediksi", "Informasi Model"],
        icons=["graph-up-arrow", "info-circle"],
        default_index=0,
        orientation="vertical",
        styles={
            "container": {
                "padding": "0!important",
                "background-color": "#004280",
                "border": "none",
                "border-radius": "0px",
                "box-shadow": "none",
            },
            "icon": {
                "color": "#eaf2f8",
                "font-size": "17px",
                "-webkit-text-stroke": "0.5px",
            },
            "nav-link": {
                "color": "#dbe6f0",
                "font-size": "15px",
                "text-align": "left",
                "margin": "6px 10px",
                "border-radius": "10px",
                "padding": "12px 14px",
                "--hover-color": "#01478A", 
            },
            "nav-link-selected": {
                "background-color": "#054D92",
                "color": "#ffffff",
                "font-weight": "600",
            },
        }
    )

df = pd.read_csv('dataset_transaksi.csv')
df['tanggal_lengkap'] = pd.to_datetime(df['tanggal_lengkap'])
df_clean = df.dropna().copy()


if pilihan == "Prediksi":
    buat_banner(
        "Prediksi & Rekomendasi Operasional",
        "Sistem Pendukung Keputusan (Decision Support System) yang dirancang untuk membantu memprediksi / memperkirakan volume transaksi loket pelayanan di masa depan.",
        ikon="🧭"
    )
    st.info("Angka yang dihasilkan adalah **estimasi** berdasarkan pola historis masa lalu, **bukan angka mutlak**. Gunakan sebagai acuan pendukung keputusan dengan tetap mempertimbangkan faktor-faktor eksternal lainnya.")

    if 'prediksi_selesai' not in st.session_state: st.session_state.prediksi_selesai = False
    if 'rentang_tersimpan' not in st.session_state: st.session_state.rentang_tersimpan = ('Januari', 'Maret')
    if 'tahun_tersimpan' not in st.session_state: st.session_state.tahun_tersimpan = 2026
    if 'hasil_prediksi_tersimpan' not in st.session_state: st.session_state.hasil_prediksi_tersimpan = None 

    with st.form(key="form_pengaturan_prediksi"): 
        col_input1, col_input2 = st.columns([2, 1])
        with col_input1:
            nama_bulan = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
                          'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember']
            rentang_bulan = st.select_slider(
                "Pilih Rentang Bulan Prediksi:",
                options=nama_bulan, 
                value=st.session_state.rentang_tersimpan 
            )
        with col_input2:
            pilihan_tahun = [2026, 2027, 2028]
            pilih_tahun = st.selectbox(
                "Pilih Tahun Prediksi:", 
                pilihan_tahun, 
                index=pilihan_tahun.index(st.session_state.tahun_tersimpan) 
            )
        tombol_prediksi = st.form_submit_button("Mulai Prediksi", type="primary")

    if tombol_prediksi:
        st.session_state.rentang_tersimpan = rentang_bulan
        st.session_state.tahun_tersimpan = pilih_tahun
        
        start_month = nama_bulan.index(rentang_bulan[0]) + 1
        end_month = nama_bulan.index(rentang_bulan[1]) + 1
        
        with st.spinner('Menjalankan Model Prediksi. Mohon tunggu...'):
            model = joblib.load('model_rf_tuning.pkl')

            tanggal_terakhir_data = df_clean['tanggal_lengkap'].max()
            tanggal_target_akhir = pd.to_datetime(f"{pilih_tahun}-{end_month}-01") + pd.offsets.MonthEnd(0)
            jumlah_hari_kedepan = (tanggal_target_akhir - tanggal_terakhir_data).days

            if jumlah_hari_kedepan <= 0:
                st.error("Silakan pilih tahun dan rentang bulan setelah Desember 2025.")
                st.session_state.prediksi_selesai = False
            else:
                kalender_baru = pd.date_range(start=tanggal_terakhir_data + pd.Timedelta(days=1),
                                              periods=jumlah_hari_kedepan)
                df_future = pd.DataFrame({'tanggal_lengkap': kalender_baru})
                df_future['tahun'] = df_future['tanggal_lengkap'].dt.year
                df_future['bulan'] = df_future['tanggal_lengkap'].dt.month
                df_future['tanggal'] = df_future['tanggal_lengkap'].dt.day
                df_future['hari'] = df_future['tanggal_lengkap'].dt.dayofweek
                df_future['akhir_pekan'] = (df_future['hari'] >= 5).astype(int)
                df_future['awal_bulan'] = (df_future['tanggal'] <= 7).astype(int)
                df_future['akhir_bulan'] = (df_future['tanggal'] >= (df_future['tanggal_lengkap'].dt.days_in_month - 7)).astype(int)

                tanggal_satu_future = df_future['tanggal_lengkap'] - pd.to_timedelta(df_future['tanggal_lengkap'].dt.day - 1, unit='D')
                hari_awal_bulan_future = tanggal_satu_future.dt.dayofweek
                df_future['minggu_ke'] = ((df_future['tanggal'] + hari_awal_bulan_future - 1) // 7) + 1

                libur_indo_future = holidays.Indonesia(years=df_future['tahun'].unique().tolist())
                df_future['hari_libur'] = df_future['tanggal_lengkap'].apply(lambda x: 1 if x in libur_indo_future else 0)
                df_future['transaksi'] = np.nan

                df_lag = df_clean[['tanggal_lengkap', 'transaksi', 'tahun', 'bulan', 'tanggal', 'hari',
                                   'akhir_pekan', 'awal_bulan', 'akhir_bulan', 'minggu_ke', 'hari_libur']].tail(30)
                df_simulasi = pd.concat([df_lag, df_future], ignore_index=True)
                index_start_predict = len(df_lag)

                for i in range(index_start_predict, len(df_simulasi)):
                    df_simulasi.loc[i, 'lag_1'] = df_simulasi.loc[i-1, 'transaksi']
                    df_simulasi.loc[i, 'lag_7'] = df_simulasi.loc[i-7, 'transaksi']
                    df_simulasi.loc[i, 'lag_14'] = df_simulasi.loc[i-14, 'transaksi']
                    df_simulasi.loc[i, 'lag_21'] = df_simulasi.loc[i-21, 'transaksi']
                    df_simulasi.loc[i, 'lag_28'] = df_simulasi.loc[i-28, 'transaksi']
                    X_hari_ini = df_simulasi.loc[[i], FITUR]
                    df_simulasi.loc[i, 'transaksi'] = model.predict(X_hari_ini)[0]

                hasil_target = df_simulasi[
                    (df_simulasi['tahun'] == pilih_tahun) &
                    (df_simulasi['bulan'] >= start_month) &
                    (df_simulasi['bulan'] <= end_month)
                ].copy()
                hasil_target['transaksi'] = hasil_target['transaksi'].round().astype(int)

                def sop_loket(t):
                    if t < 150:   return "1 Loket (Sepi)"
                    elif t <= 300: return "2 Loket (Normal - Ramai)"
                    elif t <= 600: return "3 Loket (Sangat Ramai)"
                    else:          return "Semua Loket (Lonjakan Ekstrem)"

                hasil_target['Rekomendasi Operasional'] = hasil_target['transaksi'].apply(sop_loket)

                st.session_state.hasil_prediksi_tersimpan = hasil_target
                st.session_state.prediksi_selesai = True

    if st.session_state.prediksi_selesai:
        hasil_target = st.session_state.hasil_prediksi_tersimpan
        rentang_aktif = st.session_state.rentang_tersimpan
        tahun_aktif = st.session_state.tahun_tersimpan
        
        start_month = nama_bulan.index(rentang_aktif[0]) + 1
        end_month = nama_bulan.index(rentang_aktif[1]) + 1
        teks_rentang = f"{rentang_aktif[0]}" if start_month == end_month else f"{rentang_aktif[0]} hingga {rentang_aktif[1]}"
        
        st.success(f"✅ Berhasil memprediksi data volume transaksi untuk periode {teks_rentang} {tahun_aktif}!")
        st.markdown("<hr style='border: none; height: 1.5px; background-color: #dce6f0; margin: 30px 0 25px 0;'>", unsafe_allow_html=True)

        section_title("Hasil Prediksi Volume Transaksi", "📈")
        c1, c2, c3 = st.columns(3)
        with c1: metric_card("Rata-rata Harian", f"{hasil_target['transaksi'].mean():,.0f}")
        with c2: metric_card("Puncak Tertinggi", f"{hasil_target['transaksi'].max():,.0f}")
        with c3: metric_card("Total", f"{hasil_target['transaksi'].sum():,.0f}")
        st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)

        judul_dinamis = f"Prediksi Volume Transaksi ({teks_rentang} {pilih_tahun})"
        fig_sim = px.line(
            hasil_target, 
            x='tanggal_lengkap', 
            y='transaksi', 
            markers=True, 
            title=judul_dinamis,
            labels={'tanggal_lengkap': 'Tanggal', 'transaksi': 'Volume Transaksi'}
        )
                
        fig_sim.update_traces(line_color='#004280', line_width=2.5, marker=dict(size=6, color='#3583CC'))

        fig_sim_final = style_chart(fig_sim, 500)

        fig_sim_final.update_layout(
            xaxis=dict(rangeslider=dict(visible=False), type="date"),
            margin=dict(t=65),
            title_x=0.5,
            title_xanchor='center',
            title_font=dict(color="#5b6b7b")
        )

        st.plotly_chart(fig_sim_final, use_container_width=True)

        df_unduh = hasil_target[['tanggal_lengkap', 'transaksi']].copy()
        df_unduh.rename(columns={'tanggal_lengkap': 'Tanggal', 'transaksi': 'Prediksi Transaksi'}, inplace=True)
        df_unduh['Tanggal'] = df_unduh['Tanggal'].dt.strftime('%d-%m-%Y')
        csv_prediksi = df_unduh.to_csv(index=False).encode('utf-8')

        st.download_button(
            label="📥 Unduh Data Prediksi (.csv)",
            data=csv_prediksi,
            file_name=f"data_prediksi_transaksi_{teks_rentang}_{pilih_tahun}.csv",
            mime="text/csv",
            type="primary",
        )
        st.markdown("<hr style='border: none; height: 1.5px; background-color: #dce6f0; margin: 30px 0 25px 0;'>", unsafe_allow_html=True)

        section_title("Rekomendasi Pemetaan Loket Harian", "✨")
        tabel_tampil = hasil_target[['tanggal_lengkap', 'transaksi', 'Rekomendasi Operasional']].copy()
        tabel_tampil.rename(columns={'tanggal_lengkap': 'Tanggal', 'transaksi': 'Estimasi Transaksi'}, inplace=True)
        tabel_tampil['Tanggal'] = tabel_tampil['Tanggal'].dt.strftime('%d-%m-%Y')

        def warna_baris(val):
            peta = {
                "1 Loket (Sepi)": "background-color:#e8f4fd;",
                "2 Loket (Normal - Ramai)": "background-color:#d4edda;",
                "3 Loket (Sangat Ramai)": "background-color:#fff3cd;",
                "Semua Loket (Lonjakan Ekstrem)": "background-color:#f8d7da;",
            }
            return peta.get(val, "")

        st.dataframe(
            tabel_tampil.style.applymap(warna_baris, subset=['Rekomendasi Operasional']),
            use_container_width=True, hide_index=True
        )

        csv_data = tabel_tampil.to_csv(index=False).encode('utf-8')

        st.download_button(
            label="📥 Unduh Data Rekomendasi (.csv)",
            data=csv_data,
            file_name=f"rekomendasi_loket_{teks_rentang}_{pilih_tahun}.csv",
            mime="text/csv",
            type="primary"
        )

        st.markdown("""
<div style="background-color: #e8f4fd; border-left: 6px solid #004280; border-top: 1px solid #dce6f0; border-right: 1px solid #dce6f0; border-bottom: 1px solid #dce6f0; border-radius: 8px; padding: 22px;">
    <div style="color: #004280; font-weight: 600; font-size: 16px; margin-bottom: 10px; font-family: 'Poppins', sans-serif;">
        Disclaimer (Peringatan)
    </div>
    <div style="color: #004280; font-size: 14.5px; line-height: 1.6; font-family: 'Inter', sans-serif;">
        Rekomendasi pemetaan loket ini merupakan <i>Proof of Concept</i> yang didasarkan pada asumsi distribusi beban kerja historis, dan <b>bukan</b> merupakan Standar Operasional Prosedur (SOP) baku atau resmi dari Kantor Pos. Klasifikasi beban kerja didasarkan pada kriteria berikut:
        <ul style="margin-top: 4px; margin-bottom: 0; padding-left: 20px;">
            <li><b>Kurang dari 150 transaksi</b> : Buka 1 Loket (Kondisi Sepi)</li>
            <li><b>150 - 300 transaksi</b> : Buka 2 Loket (Kondisi Normal - Ramai)</li>
            <li><b>301 - 600 transaksi</b> : Buka 3 Loket (Kondisi Sangat Ramai)</li>
            <li><b>Lebih dari 600 transaksi</b> : Buka Semua Loket (Kondisi Lonjakan Ekstrem)</li>
        </ul>
    </div>
</div>
""", unsafe_allow_html=True)


elif pilihan == "Informasi Model":
    buat_banner(
        "Informasi & Kinerja Model",
        "Ringkasan informasi mengenai pengembangan atau pembangunan model prediksi yang dilakukan.",
        ikon="🎯"
    )

    section_title("Kinerja Model Prediksi")
    k1, k2, k3 = st.columns(3)
    with k1: kpi_card("R² Score", "0.8338", "Akurasi Model")
    with k2: kpi_card("MAE", "42.75", "Error / Kesalahan Rata-rata")
    with k3: kpi_card("RMSE", "73.81", "Error / Kesalahan Besar")
    st.markdown("<div style='height:25px'></div>", unsafe_allow_html=True)

    col_kiri, col_kanan = st.columns(2)
    with col_kiri:
        html_kiri = f"""<div class="metric-card" style="padding: 24px; display: flex; flex-direction: column; height: 100%;">
<h4 style="color:#123047; margin: 0 0 10px 0; font-size: 18px;">Spesifikasi Model Prediksi</h4>
<div style="background-color: #ffffff; color: #5b6b7b; padding: 0px 0px 15px 0px; font-size: 14.5px; line-height: 1.6;">
Model dibangun menggunakan algoritma <b style="color: #004280;">Random Forest Regression</b> dengan optimasi parameter melalui <b style="color: #004280;">GridSearchCV</b> dan validasi silang <b style="color: #004280;">TimeSeriesSplit</b>.
</div>
<table style="width: 100%; border-collapse: collapse; font-size: 14.5px; border: 2px solid #e6edf5;">
<thead>
<tr style="background-color: #E8F4FD; border-bottom: 2px solid #e6edf5;">
<th style="padding: 12px 10px; text-align: left; font-weight: 600; color: #004280;">Parameter</th>
<th style="padding: 12px 10px; text-align: right; font-weight: 600; color: #004280;">Nilai</th>
</tr>
</thead>
<tbody style="background-color: #FAFAFD;>
<tr style="border-bottom: 1px solid #f0f4f8;">
<td style="padding: 12px 10px; color: #5b6b7b;">n_estimators</td>
<td style="padding: 12px 10px; color: #123047; text-align: right; font-weight: 600;">200</td>
</tr>
<tr style="border-bottom: 1px solid #f0f4f8;">
<td style="padding: 12px 10px; color: #5b6b7b;">max_depth</td>
<td style="padding: 12px 10px; color: #123047; text-align: right; font-weight: 600;">10</td>
</tr>
<tr style="border-bottom: 1px solid #f0f4f8;">
<td style="padding: 12px 10px; color: #5b6b7b;">min_samples_split</td>
<td style="padding: 12px 10px; color: #123047; text-align: right; font-weight: 600;">5</td>
</tr>
<tr>
<td style="padding: 12px 10px; color: #5b6b7b;">min_samples_leaf</td>
<td style="padding: 12px 10px; color: #123047; text-align: right; font-weight: 600;">2</td>
</tr>
</tbody>
</table>
</div>"""
        st.markdown(html_kiri, unsafe_allow_html=True)

    with col_kanan:
        total_data = 1433
        data_latih = 1146
        data_uji = 287
        
        html_kanan = f"""<div class="metric-card" style="padding: 24px; display: flex; flex-direction: column; height: 100%;">
<h4 style="color:#123047; margin: 0 0 10px 0; font-size: 18px;">Informasi Data Pengembangan Model</h4>
<table style="width: 100%; border-collapse: collapse; font-size: 14.5px; border: 2px solid #e6edf5;">
<thead>
<tr style="background-color: #E8F4FD; border-bottom: 2px solid #e6edf5;">
<th style="padding: 12px 10px; text-align: left; font-weight: 600; color: #004280;">Keterangan</th>
<th style="padding: 12px 10px; text-align: right; font-weight: 600; color: #004280;">Detail</th>
</tr>
</thead>
<tbody style="background-color: #FAFAFD;>
<tr style="border-bottom: 1px solid #f0f4f8;">
<td style="padding: 15px 10px; color: #5b6b7b;">Sumber / Dataset</td>
<td style="padding: 15px 10px; color: #123047; text-align: right; font-weight: 600;">Data Transaksi Harian (2022 - 2025)</td>
</tr>
<tr style="border-bottom: 1px solid #f0f4f8;">
<td style="padding: 15px 10px; color: #5b6b7b;">Data Pelatihan</td>
<td style="padding: 15px 10px; color: #123047; text-align: right; font-weight: 600;">{data_latih:,} Baris / Sampel</td>
</tr>
<tr style="border-bottom: 1px solid #f0f4f8;">
<td style="padding: 15px 10px; color: #5b6b7b;">Data Pengujian</td>
<td style="padding: 15px 10px; color: #123047; text-align: right; font-weight: 600;">{data_uji:,} Baris / Sampel</td>
</tr>
<tr style="border-bottom: 1px solid #f0f4f8;">
<td style="padding: 15px 10px; color: #5b6b7b;">Variabel Awal</td>
<td style="padding: 15px 10px; color: #123047; text-align: right; font-weight: 600;">tanggal_lengkap & transaksi</td>
</tr>
<tr>
<td style="padding: 15px 10px; color: #5b6b7b;">Variabel Prediktor</td>
<td style="padding: 15px 10px; color: #123047; text-align: right; font-weight: 600;">{len(FITUR)} Fitur / Variabel</td>
</tr>
</tbody>
</table>
</div>"""
        st.markdown(html_kanan, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<hr style='border: none; height: 1.5px; background-color: #dce6f0; margin: 30px 0 30px 0;'>", unsafe_allow_html=True)

    section_title("Tingkat Kepentingan Fitur (Feature Importance)")
    model = joblib.load('model_rf_tuning.pkl')
    importance = model.feature_importances_

    df_imp = pd.DataFrame({'Nama Fitur': FITUR, 'Bobot Kepentingan': importance}).sort_values(by='Bobot Kepentingan', ascending=False)
    df_imp.insert(0, 'Peringkat', range(1, len(df_imp) + 1))

    tab1, tab2 = st.tabs(["Grafik Bar", "Tabel Rincian"])
    with tab1:
        df_imp_grafik = df_imp.sort_values(by='Bobot Kepentingan', ascending=True)
        
        fig_imp = px.bar(
            df_imp_grafik, 
            x='Bobot Kepentingan', 
            y='Nama Fitur', 
            orientation='h',
            title="" 
        )

        fig_imp.update_traces(marker_color='#004280')
        
        fig_imp.update_layout(
            title_text="", 
            yaxis=dict(title='', showgrid=False),
            plot_bgcolor='rgba(0,0,0,0)', 
            margin=dict(l=0, r=20, t=0, b=0) 
        )
        
        fig_imp_final = style_chart(fig_imp, 500)
        fig_imp_final.update_xaxes(
            showgrid=True, 
            gridwidth=1,          
            gridcolor='#dce6f0',  
            title='Nilai Kepentingan'
        )
        fig_imp_final.update_yaxes(
            title='Nama Fitur / Variabel'
        )
        
        st.plotly_chart(fig_imp, use_container_width=True)
        
    with tab2:
        st.dataframe(
            df_imp.style.format({'Bobot Kepentingan': '{:.4f}'}).background_gradient(subset=['Bobot Kepentingan'], cmap='Blues'),
            use_container_width=True, hide_index=True
        )