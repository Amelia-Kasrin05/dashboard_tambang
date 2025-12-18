import streamlit as st
import pandas as pd


def inspect_dataframe(df: pd.DataFrame, title: str):
    st.subheader(title)

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Jumlah Baris", df.shape[0])
    with col2:
        st.metric("Jumlah Kolom", df.shape[1])

    st.markdown("### Daftar Kolom & Tipe Data")
    st.dataframe(
        pd.DataFrame({
            "Kolom": df.columns,
            "Tipe Data": df.dtypes.astype(str)
        }),
        use_container_width=True
    )

    st.markdown("### Data Kosong per Kolom")
    st.dataframe(
        df.isna()
          .sum()
          .reset_index(name="Jumlah Kosong")
          .rename(columns={"index": "Kolom"}),
        use_container_width=True
    )

    st.markdown("### Contoh Data (10 baris pertama)")
    st.dataframe(
        df.head(10),
        use_container_width=True
    )
