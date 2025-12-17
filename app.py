"""
app.py
Dashboard Monitoring Tambang
PT Semen Padang - Unit Perencanaan dan Pengawasan Tambang

CLEAN ARCHITECTURE:
- app.py hanya layout & pemanggilan fungsi
- Semua logic ada di modules/
"""

import streamlit as st
import sys
from pathlib import Path
from modules.visualizations import display_pareto_insight


# =====================================================
# PATH SETUP
# =====================================================
BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

# =====================================================
# IMPORT MODULES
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
# GLOBAL STYLE (NAVY SIDEBAR, LIGHT MAIN)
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
# SIDEBAR
# =====================================================
with st.sidebar:
    st.title("📊 Dashboard Tambang")
    st.caption("PT Semen Padang")

    show_user_info_sidebar()

    st.markdown("---")
    st.markdown("### 📍 Navigasi")
    page = st.radio(
        "Pilih Halaman",
        ["Dashboard Produksi", "Analisis Gangguan", "Laporan Trend"],
        label_visibility="collapsed",
    )

# =====================================================
# LOAD DATA (CACHED)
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


try:
    df_produksi = load_produksi()
    df_gangguan = load_gangguan()
except (ExcelValidationError, FileNotFoundError) as e:
    st.error(str(e))
    st.stop()

# =====================================================
# FILTERS
# =====================================================
filters = setup_sidebar_filters(df_produksi)
df_produksi_filt = apply_filters(df_produksi, filters)

# Sidebar: data freshness
with st.sidebar:
    st.markdown("---")
    st.markdown("### 📁 Status Data")

    status_p, hours_p = check_file_freshness(str(config.PRODUKSI_FILE))
    st.caption(f"{status_p} Produksi ({hours_p:.1f} jam lalu)")

    status_g, hours_g = check_file_freshness(str(config.GANGGUAN_FILE))
    st.caption(f"{status_g} Gangguan ({hours_g:.1f} jam lalu)")

# =====================================================
# PAGE 1 — DASHBOARD PRODUKSI
# =====================================================
if page == "Dashboard Produksi":
    st.title("📊 Dashboard Produksi Tambang")
    st.caption(get_period_label(filters["start_date"], filters["end_date"]))

    show_filter_summary(df_produksi, df_produksi_filt, filters)
    st.markdown("---")

    processor = DataProcessor(df_produksi_filt)
    kpi = processor.get_summary_kpi()

    create_kpi_cards(kpi)

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📈 Trend Produksi Harian")
        df_daily = processor.aggregate_by_date()
        fig = create_production_trend_chart(df_daily)
        if fig:
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🪨 Distribusi Commodity")
        df_comm = processor.aggregate_by_commodity()
        fig = create_commodity_chart(df_comm, chart_type="pie")
        if fig:
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("⏰ Perbandingan Shift")
    df_shift = processor.aggregate_by_shift()
    fig = create_shift_comparison_chart(df_shift)
    if fig:
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("🏗️ Produktivitas Excavator")
    df_prod = processor.calculate_productivity_by_excavator()
    display_productivity_table(df_prod)

# =====================================================
# PAGE 2 — ANALISIS GANGGUAN
# =====================================================
elif page == "Analisis Gangguan":
    st.title("⚠️ Analisis Gangguan Produksi")
    st.caption(get_period_label(filters["start_date"], filters["end_date"]))

    df_gang_filt = apply_gangguan_filters(df_gangguan, filters)
    gang_proc = GangguanProcessor(df_gang_filt)

    summary = gang_proc.get_summary_gangguan()
    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Gangguan", summary["total_gangguan"])
    c2.metric("Total Durasi", f"{summary['total_durasi_jam']:.1f} jam")
    c3.metric("Avg Durasi", f"{summary['avg_durasi_per_gangguan']:.0f} menit")
    c4.metric("Downtime %", f"{summary['downtime_percent']:.2f}%")

    st.markdown("---")
    st.subheader("📊 Pareto Gangguan Produksi")
    display_pareto_insight(df_kendala)


    df_kendala = gang_proc.aggregate_by_kendala()
    fig = create_pareto_chart(df_kendala)
    if fig:
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📋 Gangguan per Kendala")
        st.dataframe(df_kendala, use_container_width=True, hide_index=True)

    with col2:
        st.subheader("🔝 Top Masalah")
        st.dataframe(
            gang_proc.get_top_masalah(10),
            use_container_width=True,
            hide_index=True,
        )

# =====================================================
# PAGE 3 — LAPORAN TREND
# =====================================================
elif page == "Laporan Trend":
    st.title("📈 Laporan Trend Produksi")
    st.caption(get_period_label(filters["start_date"], filters["end_date"]))

    processor = DataProcessor(df_produksi_filt)

    st.subheader("📅 Trend Harian")
    df_daily = processor.aggregate_by_date()
    fig = create_production_trend_chart(df_daily)
    if fig:
        st.plotly_chart(fig, use_container_width=True)

    with st.expander("📊 Lihat Data Detail"):
        st.dataframe(df_daily, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("🪨 Analisis per Commodity")
    df_comm = processor.aggregate_by_commodity()

    col1, col2 = st.columns([2, 1])
    with col1:
        fig = create_commodity_chart(df_comm, chart_type="bar")
        if fig:
            st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.dataframe(df_comm, use_container_width=True, hide_index=True)

# =====================================================
# FOOTER
# =====================================================
st.markdown("---")
st.caption("© PT Semen Padang — Dashboard Internal (Read Only)")
