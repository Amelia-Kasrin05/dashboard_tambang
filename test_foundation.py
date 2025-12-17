"""
test_foundation.py
Script testing untuk modul excel_reader dan data_processor.
Jalankan: python test_foundation.py
"""

import sys
from pathlib import Path

# Pastikan root project masuk ke path
BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

from modules.excel_reader import (
    read_produksi_utsg,
    read_gangguan,
    ExcelValidationError,
    get_file_info
)
from modules.data_processor import DataProcessor, GangguanProcessor
import config


def test_excel_reader():
    """Test fungsi pembaca Excel"""
    print("\n" + "=" * 60)
    print("TEST 1: EXCEL READER")
    print("=" * 60)

    try:
        # Test file produksi
        print("\n📂 Testing: read_produksi_utsg()")
        df_produksi = read_produksi_utsg(str(config.PRODUKSI_FILE))
        print(f"   Jumlah baris: {len(df_produksi)}")
        print(f"   Kolom: {list(df_produksi.columns)}")
        print(
            f"   Periode: {df_produksi['Date'].min()} "
            f"s/d {df_produksi['Date'].max()}"
        )

        info = get_file_info(str(config.PRODUKSI_FILE))
        if info:
            print(
                f"   File info: {info['ukuran_kb']} KB, "
                f"last modified: {info['last_modified']}"
            )

        # Test file gangguan
        print("\n📂 Testing: read_gangguan()")
        df_gangguan = read_gangguan(
            str(config.GANGGUAN_FILE),
            sheet_name=config.GANGGUAN_SHEET
        )
        print(f"   Jumlah baris: {len(df_gangguan)}")
        print(f"   Kolom: {list(df_gangguan.columns)}")

        return df_produksi, df_gangguan

    except FileNotFoundError as e:
        print("\n❌ FILE TIDAK DITEMUKAN")
        print(str(e))
        return None, None

    except ExcelValidationError as e:
        print("\n❌ VALIDASI GAGAL")
        print(str(e))
        return None, None


def test_data_processor(df_produksi, df_gangguan):
    """Test fungsi processor"""
    print("\n" + "=" * 60)
    print("TEST 2: DATA PROCESSOR")
    print("=" * 60)

    if df_produksi is None:
        print("⚠️  Skip test - data produksi tidak tersedia")
        return

    print("\n📊 Testing: DataProcessor")
    processor = DataProcessor(df_produksi)

    # KPI Summary
    kpi = processor.get_summary_kpi()
    print("\n   KPI SUMMARY:")
    print(f"   - Total Tonnase: {kpi['total_tonnase']:,.0f} ton")
    print(f"   - Total Rit: {kpi['total_rit']:,.0f}")
    print(f"   - Avg Tonnase/Rit: {kpi['avg_tonnase_per_rit']:.2f}")
    print(f"   - Jumlah Excavator: {kpi['jumlah_excavator']}")
    print(f"   - Jumlah Dump Truck: {kpi['jumlah_dump_truck']}")
    print(
        f"   - Periode: {kpi['periode_data']['start_date']} "
        f"s/d {kpi['periode_data']['end_date']} "
        f"({kpi['periode_data']['jumlah_hari']} hari)"
    )

    print("\n   AGREGASI PER SHIFT (5 baris pertama):")
    print(processor.aggregate_by_shift().head().to_string(index=False))

    print("\n   PRODUKSI PER COMMODITY:")
    print(processor.aggregate_by_commodity().to_string(index=False))

    print("\n   PRODUKTIVITAS EXCAVATOR (Top 5):")
    print(
        processor.calculate_productivity_by_excavator()
        .head()
        .to_string(index=False)
    )

    if df_gangguan is not None:
        print("\n📊 Testing: GangguanProcessor")
        gang = GangguanProcessor(df_gangguan)

        summary = gang.get_summary_gangguan()
        print("\n   SUMMARY GANGGUAN:")
        print(f"   - Total Gangguan: {summary['total_gangguan']}")
        print(
            f"   - Total Durasi: "
            f"{summary['total_durasi_jam']} jam "
            f"({summary['total_durasi_menit']} menit)"
        )
        print(
            f"   - Avg Durasi/Gangguan: "
            f"{summary['avg_durasi_per_gangguan']} menit"
        )

        print("\n   GANGGUAN PER KENDALA:")
        print(gang.aggregate_by_kendala().to_string(index=False))


def main():
    print("\n" + "=" * 60)
    print("TESTING FOUNDATION MODULE")
    print("PT Semen Padang - Dashboard Tambang")
    print("=" * 60)

    config.ensure_directories()

    df_produksi, df_gangguan = test_excel_reader()
    test_data_processor(df_produksi, df_gangguan)

    print("\n" + "=" * 60)
    print("✅ TESTING SELESAI")
    print("=" * 60)


if __name__ == "__main__":
    main()
