"""
excel_reader.py
Modul untuk membaca file Excel existing PT Semen Padang
dengan STRICT VALIDATION struktur kolom.
"""

import pandas as pd
from typing import Tuple, Optional

class ExcelValidationError(Exception):
    """Custom exception untuk error validasi struktur Excel"""
    pass


def read_produksi_utsg(file_path: str) -> pd.DataFrame:
    """
    Membaca file Produksi UTSG Harian dengan validasi STRICT.
    
    Parameters:
    -----------
    file_path : str
        Path lengkap ke file Excel Produksi UTSG Harian
    
    Returns:
    --------
    pd.DataFrame
        Data produksi dengan struktur yang sudah divalidasi
    
    Raises:
    -------
    ExcelValidationError
        Jika struktur kolom tidak sesuai dengan yang ditetapkan
    FileNotFoundError
        Jika file tidak ditemukan
    """
    
    # Struktur kolom yang WAJIB (FIXED)
    REQUIRED_COLUMNS = [
    'Date', 'Time', 'Shift', 'Front', 'Commudity',
    'Excavator', 'Dump Truck', 'Dump Loc', 'Rit', 'Tonnase'
     ]

    
    try:
        # Baca Excel
        df = pd.read_excel(file_path)

        # HAPUS kolom kosong (Unnamed)
        df = df.loc[:, ~df.columns.str.contains("^Unnamed")]

        
        # Validasi jumlah kolom
        if len(df.columns) != len(REQUIRED_COLUMNS):
            raise ExcelValidationError(
                f"ERROR: Jumlah kolom tidak sesuai!\n"
                f"Expected: {len(REQUIRED_COLUMNS)} kolom\n"
                f"Found: {len(df.columns)} kolom\n"
                f"Kolom yang ditemukan: {list(df.columns)}"
            )
        
        # Validasi nama kolom PERSIS
        for i, (expected, actual) in enumerate(zip(REQUIRED_COLUMNS, df.columns)):
            if expected != actual:
                raise ExcelValidationError(
                    f"ERROR: Nama kolom ke-{i+1} tidak sesuai!\n"
                    f"Expected: '{expected}'\n"
                    f"Found: '{actual}'\n"
                    f"Pastikan file Excel memiliki kolom:\n{REQUIRED_COLUMNS}"
                )
        
        # Validasi data tidak kosong
        if df.empty:
            raise ExcelValidationError(
                "ERROR: File Excel tidak memiliki data!\n"
                "Pastikan ada baris data selain header."
            )
        
        # Konversi tipe data
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        df['Rit'] = pd.to_numeric(df['Rit'], errors='coerce')
        df['Tonnase'] = pd.to_numeric(df['Tonnase'], errors='coerce')
        
        # Validasi data kritis (Date, Rit, Tonnase tidak boleh NaN semua)
        if df['Date'].isna().all():
            raise ExcelValidationError(
                "ERROR: Kolom 'Date' tidak memiliki data valid!\n"
                "Pastikan format tanggal sudah benar."
            )
        
        print(f"✅ File Produksi UTSG berhasil dibaca: {len(df)} baris data")
        return df
        
    except FileNotFoundError:
        raise FileNotFoundError(
            f"ERROR: File tidak ditemukan!\n"
            f"Path: {file_path}\n"
            f"Pastikan file Excel sudah diupload ke folder yang benar."
        )
    except Exception as e:
        if isinstance(e, ExcelValidationError):
            raise
        raise ExcelValidationError(
            f"ERROR: Gagal membaca file Excel!\n"
            f"Detail error: {str(e)}"
        )


def read_gangguan(
    file_path: str,
    sheet_name: str = "All"
) -> pd.DataFrame:
    """
    Membaca file Gangguan Produksi EXISTING (tanpa ubah Excel).
    Menyesuaikan struktur kolom otomatis dari file PT Semen Padang.

    Mapping kolom:
    - Tanggal            -> Tanggal
    - Shift              -> Shift
    - Start              -> Start
    - End                -> End
    - Durasi             -> Durasi
    - Kelompok Masalah   -> Kendala
    - Gangguan           -> Masalah
    """

    REQUIRED_SOURCE_COLUMNS = [
        "Tanggal",
        "Shift",
        "Start",
        "End",
        "Durasi",
        "Kelompok Masalah",
        "Gangguan"
    ]

    try:
        # Baca sheet
        df_raw = pd.read_excel(file_path, sheet_name=sheet_name)

        # Validasi kolom minimal
        missing_cols = [c for c in REQUIRED_SOURCE_COLUMNS if c not in df_raw.columns]
        if missing_cols:
            raise ExcelValidationError(
                "ERROR: Struktur file Gangguan tidak sesuai!\n"
                f"Kolom wajib tidak ditemukan: {missing_cols}\n"
                f"Kolom tersedia: {list(df_raw.columns)}"
            )

        # Pilih & rename kolom ke standar dashboard
        df = df_raw[
            [
                "Tanggal",
                "Shift",
                "Start",
                "End",
                "Durasi",
                "Kelompok Masalah",
                "Gangguan"
            ]
        ].copy()

        df.rename(
            columns={
                "Kelompok Masalah": "Kendala",
                "Gangguan": "Masalah"
            },
            inplace=True
        )

        # Convert tanggal
        df["Tanggal"] = pd.to_datetime(df["Tanggal"], errors="coerce")

        # Bersihkan NaN
        df["Shift"] = df["Shift"].fillna("Unknown")
        df["Kendala"] = df["Kendala"].fillna("Tidak Diketahui")
        df["Masalah"] = df["Masalah"].fillna("Tidak Diketahui")

        # Validasi isi
        if df.empty:
            raise ExcelValidationError(
                "ERROR: Sheet gangguan tidak memiliki data valid."
            )

        print(
            f"✅ File Gangguan berhasil dibaca: {len(df)} baris "
            f"dari sheet '{sheet_name}'"
        )

        return df

    except FileNotFoundError:
        raise FileNotFoundError(
            f"ERROR: File gangguan tidak ditemukan!\nPath: {file_path}"
        )

    except ValueError as e:
        if "Worksheet" in str(e):
            raise ExcelValidationError(
                f"ERROR: Sheet '{sheet_name}' tidak ditemukan.\n"
                "Pastikan nama sheet sesuai dengan file Excel."
            )
        raise

    except Exception as e:
        if isinstance(e, ExcelValidationError):
            raise
        raise ExcelValidationError(
            f"ERROR: Gagal membaca file Gangguan.\nDetail: {str(e)}"
        )


def get_file_info(file_path: str) -> dict:
    """
    Mendapatkan informasi metadata file Excel.
    
    Parameters:
    -----------
    file_path : str
        Path lengkap ke file Excel
    
    Returns:
    --------
    dict
        Informasi file (nama, ukuran, last modified, dll)
    """
    import os
    from datetime import datetime
    
    try:
        stat = os.stat(file_path)
        return {
            'nama_file': os.path.basename(file_path),
            'ukuran_kb': round(stat.st_size / 1024, 2),
            'last_modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
            'path': file_path
        }
    except FileNotFoundError:
        return None