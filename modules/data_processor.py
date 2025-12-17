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

        # Normalisasi nama kolom
        if "Commudity" in self.df.columns and "Commodity" not in self.df.columns:
            self.df.rename(columns={"Commudity": "Commodity"}, inplace=True)

        # Pastikan numeric
        self.df["Rit"] = pd.to_numeric(self.df["Rit"], errors="coerce").fillna(0)
        self.df["Tonnase"] = pd.to_numeric(self.df["Tonnase"], errors="coerce").fillna(0)

    # -----------------------------
    def aggregate_by_date(self):
        if self.df.empty:
            return pd.DataFrame(columns=["Date", "Total_Rit", "Total_Tonnase"])

        return (
            self.df.groupby("Date", as_index=False)
            .agg(
                Total_Rit=("Rit", "sum"),
                Total_Tonnase=("Tonnase", "sum"),
            )
            .sort_values("Date")
        )

    # -----------------------------
    def aggregate_by_shift(self):
        if self.df.empty:
            return pd.DataFrame(columns=["Shift", "Total_Rit", "Total_Tonnase"])

        return (
            self.df.groupby("Shift", as_index=False)
            .agg(
                Total_Rit=("Rit", "sum"),
                Total_Tonnase=("Tonnase", "sum"),
            )
            .sort_values("Total_Tonnase", ascending=False)
        )

    # -----------------------------
    def aggregate_by_commodity(self):
        if self.df.empty:
            return pd.DataFrame(columns=["Commodity", "Total_Tonnase"])

        return (
            self.df.groupby("Commodity", as_index=False)
            .agg(Total_Tonnase=("Tonnase", "sum"))
            .sort_values("Total_Tonnase", ascending=False)
        )

    # -----------------------------
    def calculate_productivity_by_excavator(self):
        if self.df.empty:
            return pd.DataFrame()

        df = (
            self.df.groupby("Excavator", as_index=False)
            .agg(
                Total_Tonnase=("Tonnase", "sum"),
                Total_Rit=("Rit", "sum"),
                Jam_Kerja=("Time", "count"),
            )
        )

        df["Avg_Ton_per_Rit"] = np.where(
            df["Total_Rit"] > 0, df["Total_Tonnase"] / df["Total_Rit"], 0
        ).round(2)

        df["Produktivitas_Ton_per_Jam"] = np.where(
            df["Jam_Kerja"] > 0, df["Total_Tonnase"] / df["Jam_Kerja"], 0
        ).round(2)

        return df.sort_values("Total_Tonnase", ascending=False)

    # -----------------------------
    def get_summary_kpi(self) -> Dict:
        if self.df.empty:
            return {
                "total_tonnase": 0,
                "total_rit": 0,
                "avg_tonnase_per_rit": 0,
                "jumlah_excavator": 0,
                "jumlah_dump_truck": 0,
                "periode_data": {"jumlah_hari": 0},
            }

        total_tonnase = self.df["Tonnase"].sum()
        total_rit = self.df["Rit"].sum()

        start = self.df["Date"].min()
        end = self.df["Date"].max()
        jumlah_hari = (end - start).days + 1

        return {
            "total_tonnase": total_tonnase,
            "total_rit": total_rit,
            "avg_tonnase_per_rit": round(total_tonnase / total_rit, 2) if total_rit else 0,
            "jumlah_excavator": self.df["Excavator"].nunique(),
            "jumlah_dump_truck": self.df["Dump Truck"].nunique(),
            "periode_data": {"jumlah_hari": jumlah_hari},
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
