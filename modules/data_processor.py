"""
data_processor.py
Modul untuk agregasi dan kalkulasi KPI dari data mentah Excel.
Semua proses dilakukan di Python, TIDAK mengubah Excel asli.

PT Semen Padang - Unit Perencanaan dan Pengawasan Tambang
"""

import pandas as pd
import numpy as np
from typing import Dict


# =====================================================
# PRODUKSI PROCESSOR
# =====================================================
class DataProcessor:
    def __init__(self, df_produksi: pd.DataFrame):
        self.df = df_produksi.copy()

        # Normalisasi kolom
        if "Commudity" in self.df.columns and "Commodity" not in self.df.columns:
            self.df.rename(columns={"Commudity": "Commodity"}, inplace=True)

        # Pastikan tipe data
        self.df["Date"] = pd.to_datetime(self.df["Date"], errors="coerce")
        self.df["Tonnase"] = pd.to_numeric(self.df["Tonnase"], errors="coerce").fillna(0)

        # Drop baris tanpa Date (tidak bisa dianalisis)
        self.df = self.df.dropna(subset=["Date"])

    # -----------------------------
    def aggregate_by_date(self):
        return (
            self.df.groupby("Date", as_index=False)
            .agg(Total_Tonnase=("Tonnase", "sum"))
            .sort_values("Date")
        )

    # -----------------------------
    def aggregate_by_shift(self):
        return (
            self.df.groupby("Shift", as_index=False)
            .agg(Total_Tonnase=("Tonnase", "sum"))
            .sort_values("Total_Tonnase", ascending=False)
        )

    # -----------------------------
    def aggregate_by_excavator(self, top_n=10):
        df = (
            self.df.groupby("Excavator", as_index=False)
            .agg(Total_Tonnase=("Tonnase", "sum"))
            .sort_values("Total_Tonnase", ascending=False)
        )
        return df.head(top_n)

    # -----------------------------
    def get_summary_kpi(self) -> Dict:
        total_tonnase = self.df["Tonnase"].sum()
        jumlah_hari = self.df["Date"].nunique()
        jumlah_excavator = self.df["Excavator"].nunique()

        avg_per_hari = total_tonnase / jumlah_hari if jumlah_hari else 0

        return {
            "total_tonnase": round(total_tonnase, 2),
            "avg_tonnase_per_hari": round(avg_per_hari, 2),
            "jumlah_hari_produksi": jumlah_hari,
            "jumlah_excavator": jumlah_excavator,
        }



# =====================================================
# GANGGUAN PROCESSOR (FIXED & NORMALIZED)
# =====================================================
class GangguanProcessor:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self._parse_durasi()

    # -----------------------------
    def _parse_durasi(self):
        def parse(val):
            if pd.isna(val):
                return 0
            if isinstance(val, (int, float)):
                if 0 < val < 1:  # Excel time
                    return val * 24 * 60
                return float(val)
            s = str(val).lower()
            menit = 0
            if "jam" in s:
                try:
                    menit += float(s.split("jam")[0]) * 60
                except:
                    pass
            if "menit" in s:
                try:
                    menit += float(s.split("menit")[0].split()[-1])
                except:
                    pass
            return menit

        self.df["Durasi_Menit"] = self.df["Durasi"].apply(parse)

    # -----------------------------
    def get_summary_gangguan(self) -> Dict:
        total_menit = self.df["Durasi_Menit"].sum()
        total_jam = total_menit / 60
        total_hari = total_jam / 24

        return {
            "total_gangguan": len(self.df),
            "total_durasi_menit": round(total_menit, 2),
            "total_durasi_jam": round(total_jam, 2),
            "total_durasi_hari": round(total_hari, 2),
            "avg_durasi_per_gangguan": round(
                total_menit / len(self.df), 2
            )
            if len(self.df)
            else 0,
        }

    # -----------------------------
    def aggregate_by_kendala(self):
        if self.df.empty:
            return pd.DataFrame()

        df = (
            self.df.groupby("Kendala", as_index=False)
            .agg(
                Frekuensi=("Kendala", "count"),
                Total_Durasi_Menit=("Durasi_Menit", "sum"),
            )
            .sort_values("Total_Durasi_Menit", ascending=False)
        )

        df["Persen_Frekuensi"] = (
            df["Frekuensi"] / df["Frekuensi"].sum() * 100
        ).round(2)

        # 🔴 KONVERSI KE HARI (INI PENTING)
        df["Total_Durasi_Hari"] = (df["Total_Durasi_Menit"] / 60 / 24).round(2)

        return df

    # -----------------------------
    def get_top_masalah(self, n=10):
        return (
            self.df["Masalah"]
            .value_counts()
            .head(n)
            .reset_index()
            .rename(columns={"index": "Masalah", "Masalah": "Frekuensi"})
        )
