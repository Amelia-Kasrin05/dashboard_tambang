# modules/map_tracker.py

import pandas as pd
import plotly.express as px
from PIL import Image
import streamlit as st
from datetime import date


# ==============================
# LOAD DAILY SCHEDULE (AMAN)
# ==============================
def load_daily_schedule(file_path: str) -> pd.DataFrame:
    df = pd.read_excel(file_path)

    # WAJIB: parsing tanggal
    df["Tanggal"] = pd.to_datetime(
        df["Tanggal"],
        dayfirst=True,
        errors="coerce"
    ).dt.date

    # Pastikan Grid_X & Grid_Y numerik
    df["Grid_X"] = pd.to_numeric(df["Grid_X"], errors="coerce")
    df["Grid_Y"] = pd.to_numeric(df["Grid_Y"], errors="coerce")

    # Drop data rusak
    df = df.dropna(subset=["Tanggal", "Grid_X", "Grid_Y"])

    return df


# ==============================
# HALAMAN MAP TRACKER
# ==============================
def show_map_page(df: pd.DataFrame, map_image_path: str):
    st.title("🗺️ Daily Scheduling Map")

    if df.empty:
        st.warning("Data daily schedule kosong.")
        return

    # ================= FILTER =================
    available_dates = sorted(df["Tanggal"].unique())

    selected_date = st.date_input(
        "📅 Pilih Tanggal",
        value=available_dates[-1],   # default terbaru
        min_value=available_dates[0],
        max_value=available_dates[-1],
    )

    shift_options = sorted(df["Shift"].unique())
    selected_shift = st.multiselect(
        "⏱️ Pilih Shift",
        shift_options,
        default=shift_options,
    )

    # ================= FILTER DATA =================
    df_map = df[
        (df["Tanggal"] == selected_date) &
        (df["Shift"].isin(selected_shift))
    ]

    if df_map.empty:
        st.info("Tidak ada aktivitas pada tanggal & shift ini.")
        return

    # ================= LOAD MAP =================
    img = Image.open(map_image_path)
    width, height = img.size

    # ================= PLOT =================
    fig = px.scatter(
        df_map,
        x="Grid_X",
        y="Grid_Y",
        text="Alat_Muat",
        hover_name="Label",
    )

    fig.update_traces(
        marker=dict(size=14, color="#1f77b4"),
        textposition="top center"
    )

    fig.update_layout(
        xaxis=dict(range=[0, width], visible=False),
        yaxis=dict(range=[height, 0], visible=False),
        images=[dict(
            source=img,
            x=0,
            y=0,
            xref="x",
            yref="y",
            sizex=width,
            sizey=height,
            sizing="stretch",
            layer="below"
        )],
        margin=dict(l=0, r=0, t=30, b=0),
        height=720
    )

    st.plotly_chart(fig, use_container_width=True)
