"""
Dashboard Monitoring Tambang
PT Semen Padang - Unit Perencanaan dan Pengawasan Tambang

CLEAN ARCHITECTURE:
- app.py hanya layout & routing
- Semua logic ada di modules/
"""

import streamlit as st
import sys
from pathlib import Path

# =====================================================
# PATH SETUP
# =====================================================
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

# =====================================================
# IMPORT CONFIG & MODULES
# =====================================================
import config

from modules.auth import check_authentication, show_user_info_sidebar
from modules.excel_reader import (
    read_produksi_utsg,
    read_gangguan,
    ExcelValidationError,
)
from modules.data_processor import DataProcessor, GangguanProcessor
from modules.filters import (
    setup_sidebar_filters,
    apply_filters,
    apply_gangguan_filters,
    show_filter_summary,
)
from modules.visualizations import (
    create_kpi_cards,
    create_production_trend_chart,
    create_commodity_chart,
    create_shift_comparison_chart,
    display_productivity_table,
    create_pareto_chart,
)
from modules.utils import check_file_freshness, get_period_label
from modules.map_tracker import load_daily_schedule, show_map_page
from modules.data_inspector import inspect_dataframe   # 🆕


# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="Dashboard Tambang | PT Semen Padang",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =====================================================
# GLOBAL STYLE
# =====================================================
st.markdown(
    """
    <style>
    [data-testid="stSidebar"] {
        background-color: #1E3A5F;
    }
    [data-testid="stSidebar"] * {
        color: white !important;
    }
    .main {
        background-color: #F8F9FA;
    }
    h1, h2, h3 {
        color: #1E3A5F;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =====================================================
# AUTHENTICATION
# =====================================================
if not check_authentication():
    st.stop()

# =====================================================
# SIDEBAR NAVIGATION (SATU-SATUNYA)
# =====================================================
with st.sidebar:
    st.title("📊 Dashboard Tambang")
    st.caption("PT Semen Padang")

    show_user_info_sidebar()
    st.markdown("---")

    page = st.radio(
        "Navigasi",
        [
            "📁 Data Inspector",
            "📊 Dashboard Produksi",
            "⚠️ Analisis Gangguan",
            "📈 Laporan Trend",
            "🗺️ Daily Scheduling Map",
        ],
        label_visibility="collapsed",
    )

# =====================================================
# LOAD DATA (CACHED & SAFE)
# =====================================================
@st.cache_data(ttl=300)
def load_produksi():
    return read_produksi_utsg(str(config.PRODUKSI_FILE))


@st.cache_data(ttl=300)
def load_gangguan():
    return read_gangguan(
        str(config.GANGGUAN_FILE),
        sheet_name=config.GANGGUAN_SHEET,
    )


@st.cache_data(ttl=60)
def load_schedule():
    return load_daily_schedule(str(config.DAILY_SCHEDULE_FILE))


try:
    df_produksi = load_produksi()
    df_gangguan = load_gangguan()
    df_schedule = load_schedule()
except (ExcelValidationError, FileNotFoundError) as e:
    st.error(str(e))
    st.stop()

# =====================================================
# SIDEBAR — STATUS DATA
# =====================================================
with st.sidebar:
    st.markdown("---")
    st.markdown("### 📁 Status Data")

    status_p, hours_p = check_file_freshness(str(config.PRODUKSI_FILE))
    st.caption(f"{status_p} Produksi ({hours_p:.1f} jam lalu)")

    status_g, hours_g = check_file_freshness(str(config.GANGGUAN_FILE))
    st.caption(f"{status_g} Gangguan ({hours_g:.1f} jam lalu)")

# =====================================================
# PAGE: DATA INSPECTOR (FONDASI)
# =====================================================
if page == "📁 Data Inspector":
    st.title("📁 Data Inspector")

    inspect_dataframe(df_produksi, "Produksi UTSG Harian")
    st.markdown("---")
    inspect_dataframe(df_gangguan, "Gangguan Produksi")

# =====================================================
# PAGE: DASHBOARD PRODUKSI
# =====================================================
elif page == "📊 Dashboard Produksi":
    filters = setup_sidebar_filters(df_produksi)
    df_produksi_filt = apply_filters(df_produksi, filters)

    # ===== HEADER HALAMAN =====
    st.title("📊 Dashboard Produksi Tambang")
    st.caption(
        "Ringkasan produksi berbasis agregasi harian dan shift. "
        "Data bersumber dari Produksi UTSG Harian (read-only)."
    )
    st.caption(get_period_label(filters["start_date"], filters["end_date"]))

    show_filter_summary(df_produksi, df_produksi_filt, filters)
    st.markdown("---")

    processor = DataProcessor(df_produksi_filt)
    kpi = processor.get_summary_kpi()
    create_kpi_cards(kpi)

    st.caption(
        "KPI menampilkan total produksi (tonnase), rata-rata per hari, "
        "jumlah hari produksi aktif, dan jumlah excavator yang tercatat."
    )


    st.markdown("---")
    st.subheader("📈 Trend Produksi Harian")
    st.caption(
        "Menunjukkan total tonnase per hari. "
        "Fluktuasi mencerminkan variasi aktivitas dan kelengkapan data."
    )

    fig = create_production_trend_chart(
        processor.aggregate_by_date()
    )
    if fig:
        st.plotly_chart(fig, use_container_width=True)


   # with col2:
   # st.subheader("🪨 Distribusi Commodity")
   # fig = create_commodity_chart(processor.aggregate_by_commodity(), "pie")
   # if fig:
   # st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("⏰ Perbandingan Produksi per Shift")
    st.caption(
        "Membandingkan total tonnase antar shift pada periode terpilih "
        "untuk melihat kontribusi relatif setiap shift."
    )

    fig = create_shift_comparison_chart(
        processor.aggregate_by_shift()
    )
    if fig:
        st.plotly_chart(fig, use_container_width=True)


  #  st.markdown("---")
  #  st.subheader("🏗️ Produktivitas Excavator")
  #  display_productivity_table(
  #      processor.calculate_productivity_by_excavator()
  #  )

# =====================================================
# PAGE: ANALISIS GANGGUAN
# =====================================================
elif page == "⚠️ Analisis Gangguan":
    filters = setup_sidebar_filters(df_produksi)
    df_gang_filt = apply_gangguan_filters(df_gangguan, filters)

    st.title("⚠️ Analisis Gangguan Produksi")
    st.caption(
    "Analisis gangguan berbasis durasi dan frekuensi untuk mengidentifikasi "
    "penyebab dominan (prinsip Pareto 80%). Data bersumber dari Gangguan Produksi."
     )
    st.caption(get_period_label(filters["start_date"], filters["end_date"]))

    gang_proc = GangguanProcessor(df_gang_filt)
    summary = gang_proc.get_summary_gangguan()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Gangguan", summary["total_gangguan"])
    c2.metric("Total Durasi", f"{summary['total_durasi_jam']:.1f} jam")
    c3.metric("Avg Durasi", f"{summary['avg_durasi_per_gangguan']:.0f} menit")
    c4.metric("Downtime %", f"{summary.get('downtime_percent', 0):.2f}%")

    st.markdown("---")
    st.subheader("📊 Pareto Gangguan (Berdasarkan Durasi)")
    st.caption(
    "Grafik Pareto menunjukkan gangguan dengan kontribusi durasi terbesar. "
    "Fokus perbaikan diarahkan pada penyebab yang membentuk sekitar 80% "
    "total durasi gangguan."
)
    fig = create_pareto_chart(gang_proc.aggregate_by_kendala())
    if fig:
        st.plotly_chart(fig, use_container_width=True)

    st.caption(
    "Ringkasan KPI gangguan pada periode terpilih. "
    "Durasi dihitung dalam menit dan dikonversi ke jam untuk kemudahan interpretasi."
 ) 


# =====================================================
# PAGE: LAPORAN TREND
# =====================================================
elif page == "📈 Laporan Trend":
    filters = setup_sidebar_filters(df_produksi)
    df_filt = apply_filters(df_produksi, filters)

    st.title("📈 Laporan Trend Produksi")
    st.caption(get_period_label(filters["start_date"], filters["end_date"]))

    fig = create_production_trend_chart(
        DataProcessor(df_filt).aggregate_by_date()
    )
    if fig:
        st.plotly_chart(fig, use_container_width=True)

# =====================================================
# PAGE: DAILY SCHEDULING MAP
# =====================================================
elif page == "🗺️ Daily Scheduling Map":
    show_map_page(df_schedule, str(config.MAP_IMAGE))

# =====================================================
# FOOTER
# =====================================================
st.markdown("---")
st.caption("© PT Semen Padang — Dashboard Internal (Read Only)")

