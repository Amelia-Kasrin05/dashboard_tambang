from pathlib import Path

# Base directory project
BASE_DIR = Path(__file__).parent

# Folder data
DATA_DIR = BASE_DIR / "data"
EXCEL_INPUT_DIR = DATA_DIR / "excel_input"
BACKUP_DIR = DATA_DIR / "backup"

# File Excel utama
PRODUKSI_FILE = EXCEL_INPUT_DIR / "Produksi UTSG Harian.xlsx"
GANGGUAN_FILE = EXCEL_INPUT_DIR / "Gangguan Produksi 2025 baru.xlsx"

# Sheet name gangguan
GANGGUAN_SHEET = "All"

def ensure_directories():
    EXCEL_INPUT_DIR.mkdir(parents=True, exist_ok=True)
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    print("✅ Struktur folder data siap")

if __name__ == "__main__":
    ensure_directories()
