import streamlit as st
import plotly.express as px
from plotly.subplots import make_subplots


# =====================================================
# KPI CARDS
# =====================================================
def create_kpi_cards(kpi: dict):
    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Tonnase", f"{kpi.get('total_tonnase', 0):,.0f} ton")
    c2.metric("Total Rit", f"{kpi.get('total_rit', 0):,.0f}")
    c3.metric("Avg Ton/Rit", f"{kpi.get('avg_tonnase_per_rit', 0):.2f}")
    c4.metric(
        "Alat Aktif",
        f"{kpi.get('jumlah_excavator', 0)} | {kpi.get('jumlah_dump_truck', 0)}"
    )

def display_pareto_insight(df_kendala):
    """
    Menampilkan insight otomatis berbasis Pareto (80/20)
    Gaya laporan PDF Linda
    """
    if df_kendala is None or df_kendala.empty:
        st.info("ℹ️ Tidak ada data gangguan untuk dianalisis.")
        return

    df_sorted = (
        df_kendala
        .sort_values("Total_Durasi_Menit", ascending=False)
        .reset_index(drop=True)
    )

    df_sorted["Kumulatif"] = df_sorted["Persen_Frekuensi"].cumsum()
    pareto_80 = df_sorted[df_sorted["Kumulatif"] <= 80]

    st.markdown("### 💡 Insight Otomatis Gangguan Produksi")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "Jumlah Kendala Prioritas",
            f"{len(pareto_80)}"
        )

    with c2:
        st.metric(
            "Total Durasi Prioritas",
            f"{pareto_80['Total_Durasi_Menit'].sum() / 60:.1f} jam"
        )

    with c3:
        st.metric(
            "Kontribusi (%)",
            f"{pareto_80['Persen_Frekuensi'].sum():.1f}%"
        )

    st.markdown("🔴 **Kendala Prioritas (Perlu Tindakan Segera):**")

    for i, row in pareto_80.iterrows():
        st.markdown(
            f"{i+1}. **{row['Kendala']}** – "
            f"{row['Total_Durasi_Menit']:.0f} menit "
            f"({row['Persen_Frekuensi']:.1f}%)"
        )

# =====================================================
# TREND PRODUKSI HARIAN
# =====================================================
def create_production_trend_chart(df, title="Trend Produksi Harian"):
    if df is None or df.empty:
        st.info("ℹ️ Tidak ada data produksi.")
        return None

    fig = px.line(
        df,
        x="Date",
        y="Total_Tonnase",
        markers=True,
        title=title
    )

    fig.update_layout(
        xaxis_title="Tanggal",
        yaxis_title="Total Tonnase (ton)",
        template="plotly_white",
        height=420
    )

    return fig


# =====================================================
# COMMODITY CHART
# =====================================================
def create_commodity_chart(df, chart_type="pie"):
    if df is None or df.empty:
        st.info("ℹ️ Data commodity kosong.")
        return None

    if chart_type == "pie":
        fig = px.pie(
            df,
            names="Commodity",
            values="Total_Tonnase",
            hole=0.4
        )
    else:
        fig = px.bar(
            df,
            x="Commodity",
            y="Total_Tonnase"
        )

    fig.update_layout(template="plotly_white")
    return fig


# =====================================================
# SHIFT COMPARISON
# =====================================================
def create_shift_comparison_chart(df):
    if df is None or df.empty:
        st.info("ℹ️ Data shift kosong.")
        return None

    fig = px.bar(
        df,
        x="Shift",
        y="Total_Tonnase",
        color="Shift",
        title="Produksi per Shift"
    )

    fig.update_layout(template="plotly_white")
    return fig


# =====================================================
# PRODUCTIVITY TABLE
# =====================================================
def display_productivity_table(df):
    if df is None or df.empty:
        st.info("ℹ️ Data produktivitas kosong.")
        return

    st.dataframe(df, use_container_width=True, hide_index=True)


# =====================================================
# PARETO CHART GANGGUAN
# =====================================================
def create_pareto_chart(df):
    if df is None or df.empty:
        st.info("ℹ️ Data gangguan kosong.")
        return None

    df = df.sort_values("Total_Durasi_Menit", ascending=False)
    df["Kumulatif"] = df["Persen_Frekuensi"].cumsum()

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_bar(
        x=df["Kendala"],
        y=df["Total_Durasi_Menit"],
        name="Durasi (menit)"
    )

    fig.add_scatter(
        x=df["Kendala"],
        y=df["Kumulatif"],
        mode="lines+markers",
        name="Kumulatif (%)",
        secondary_y=True
    )

    fig.add_hline(
        y=80,
        line_dash="dash",
        line_color="red",
        secondary_y=True
    )

    fig.update_layout(
        title="Pareto Gangguan Produksi",
        height=450,
        template="plotly_white"
    )

    fig.update_yaxes(title_text="Durasi (menit)", secondary_y=False)
    fig.update_yaxes(title_text="Kumulatif (%)", secondary_y=True)

    return fig
