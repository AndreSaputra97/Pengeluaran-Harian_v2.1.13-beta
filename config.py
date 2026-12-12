from pathlib import Path

APP_DIR = Path.home() / "Documents" / "Aplikasi Keuangan"
APP_DIR.mkdir(exist_ok=True)

DB_PATH = APP_DIR / "pengeluaran.db"
EXCEL_PATH = APP_DIR / "pengeluaran.xlsx"
