from pathlib import Path

# =====================================================
# BASE DIRECTORY
# =====================================================
BASE_DIR = Path(__file__).parent

# =====================================================
# EXCEL INPUT DIRECTORY
# =====================================================
EXCEL_DIR = BASE_DIR / "data" / "excel_input"

# =====================================================
# FILE EXCEL UTAMA
# =====================================================
PRODUKSI_FILE = EXCEL_DIR / "Produksi UTSG Harian.xlsx"
GANGGUAN_FILE = EXCEL_DIR / "Gangguan Produksi 2025 baru.xlsx"
GANGGUAN_SHEET = "All"

# =====================================================
# 🗺️ DAILY SCHEDULING
# =====================================================
DAILY_SCHEDULE_FILE = EXCEL_DIR / "daily_schedule.xlsx"

# =====================================================
# 🗺️ MAP IMAGE (FUTAMBANG)
# =====================================================
MAP_IMAGE = BASE_DIR / "assets" / "FUTAMBANG.jpg"

# =====================================================
# AUTH CONFIG
# =====================================================
APP_NAME = "Dashboard Tambang PT Semen Padang"

USERS = {
    "admin": {
        "password": "admin123",
        "role": "Administrator"
    },
    "user": {
        "password": "user123",
        "role": "User"
    }
}
