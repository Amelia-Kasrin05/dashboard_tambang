import streamlit as st
import pandas as pd

def setup_sidebar_filters(df: pd.DataFrame) -> dict:
    st.sidebar.markdown("### 🔎 Filter Data")

    min_date = df["Date"].min()
    max_date = df["Date"].max()

    periode = st.sidebar.selectbox(
        "Periode",
        ["Hari Ini", "7 Hari Terakhir", "30 Hari Terakhir", "Bulan Ini", "Semua Data", "Custom"]
    )

    if periode == "Hari Ini":
        start_date = end_date = max_date
    elif periode == "7 Hari Terakhir":
        start_date = max_date - pd.Timedelta(days=6)
        end_date = max_date
    elif periode == "30 Hari Terakhir":
        start_date = max_date - pd.Timedelta(days=29)
        end_date = max_date
    elif periode == "Bulan Ini":
        start_date = max_date.replace(day=1)
        end_date = max_date
    elif periode == "Custom":
        start_date, end_date = st.sidebar.date_input(
            "Pilih Tanggal",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )
    else:
        start_date, end_date = min_date, max_date

    shift = st.sidebar.multiselect(
        "Shift",
        options=sorted(df["Shift"].dropna().unique()),
        default=sorted(df["Shift"].dropna().unique())
    )

    commodity_col = "Commodity" if "Commodity" in df.columns else "Commudity"
    commodity = st.sidebar.multiselect(
        "Commodity",
        options=sorted(df[commodity_col].dropna().unique()),
        default=sorted(df[commodity_col].dropna().unique())
    )

    return {
        "start_date": pd.to_datetime(start_date),
        "end_date": pd.to_datetime(end_date),
        "shift": shift,
        "commodity": commodity,
        "commodity_col": commodity_col
    }

def apply_filters(df: pd.DataFrame, f: dict) -> pd.DataFrame:
    return df[
        (df["Date"] >= f["start_date"]) &
        (df["Date"] <= f["end_date"]) &
        (df["Shift"].isin(f["shift"])) &
        (df[f["commodity_col"]].isin(f["commodity"]))
    ].copy()

def apply_gangguan_filters(df: pd.DataFrame, f: dict) -> pd.DataFrame:
    if "Tanggal" not in df.columns:
        return df
    return df[
        (df["Tanggal"] >= f["start_date"]) &
        (df["Tanggal"] <= f["end_date"])
    ].copy()

def show_filter_summary(df_all, df_filtered, f):
    st.caption(
        f"Menampilkan **{len(df_filtered)}** dari **{len(df_all)}** data "
        f"({f['start_date'].date()} s/d {f['end_date'].date()})"
    )
