import streamlit as st
import pandas as pd

def setup_sidebar_filters(df):
    st.sidebar.markdown("## 🎯 Filter Data")

    # =========================
    # DATE FILTER
    # =========================
    min_date = df["Date"].min()
    max_date = df["Date"].max()

    start_date, end_date = st.sidebar.date_input(
        "Periode",
        [min_date, max_date],
        min_value=min_date,
        max_value=max_date
    )

    # =========================
    # SHIFT FILTER
    # =========================
    shift_options = sorted(df["Shift"].dropna().unique())
    selected_shift = st.sidebar.multiselect(
        "Shift",
        shift_options,
        default=shift_options
    )

    # ===== FILTER BLOK =====
    blok_list = sorted(df["BLOK"].dropna().unique()) if "BLOK" in df.columns else []

    selected_blok = st.sidebar.multiselect(
    "BLOK",
    options=blok_list,
    default=blok_list
   )
def apply_filters(df, filters):
    df_filt = df.copy()

    # Date filter
    df_filt = df_filt[
        (df_filt["Date"] >= filters["start_date"]) &
        (df_filt["Date"] <= filters["end_date"])
    ]

    # Shift filter
    if filters["shift"]:
        df_filt = df_filt[df_filt["Shift"].isin(filters["shift"])]

    # BLOK filter (INI YANG SEBELUMNYA BELUM ADA)
    if "BLOK" in df_filt.columns and filters["blok"]:
        df_filt = df_filt[df_filt["BLOK"].isin(filters["blok"])]

    # Front filter
    if filters["front"]:
        df_filt = df_filt[df_filt["Front"].isin(filters["front"])]

    # Commodity filter
    if filters["commodity"]:
        df_filt = df_filt[df_filt["Commodity"].isin(filters["commodity"])]

    # Excavator filter
    if filters["excavator"]:
        df_filt = df_filt[df_filt["Excavator"].isin(filters["excavator"])]

    # =========================
    # FRONT FILTER
    # =========================
    front_options = sorted(df["Front"].dropna().unique())
    selected_front = st.sidebar.multiselect(
        "Front",
        front_options,
        default=front_options
    )

    # =========================
    # COMMODITY FILTER
    # =========================
    commodity_options = sorted(df["Commodity"].dropna().unique())
    selected_commodity = st.sidebar.multiselect(
        "Commodity",
        commodity_options,
        default=commodity_options
    )

    # =========================
    # EXCAVATOR FILTER
    # =========================
    excavator_options = sorted(df["Excavator"].dropna().unique())
    selected_excavator = st.sidebar.multiselect(
        "Excavator",
        excavator_options,
        default=excavator_options
    )

    return {
        "start_date": pd.to_datetime(start_date),
        "end_date": pd.to_datetime(end_date),
        "shift": selected_shift,
        "blok": selected_blok,
        "front": selected_front,
        "commodity": selected_commodity,
        "excavator": selected_excavator,
    }
