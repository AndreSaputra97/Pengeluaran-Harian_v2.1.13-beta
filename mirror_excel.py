from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from config import EXCEL_PATH
from pathlib import Path
import os


APP_DIR = Path.home() / "Documents" / "Aplikasi Keuangan"
APP_DIR.mkdir(exist_ok=True)

FILE = APP_DIR / "pengeluaran.xlsx"

BOLD = Font(bold=True)
CENTER = Alignment(horizontal="center")
RIGHT = Alignment(horizontal="right")

THICK_BORDER = Border(
    left=Side(style="thick"),
    right=Side(style="thick"),
    top=Side(style="thick"),
    bottom=Side(style="thick")
)


# ================= UTIL =================
def auto_adjust_column_width(ws, start_col, end_col):
    for col in range(start_col, end_col + 1):
        max_length = 0
        col_letter = get_column_letter(col)
        for cell in ws[col_letter]:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max_length + 4


def apply_border(ws, start_row, end_row, start_col, end_col):
    for r in range(start_row, end_row + 1):
        for c in range(start_col, end_col + 1):
            ws.cell(row=r, column=c).border = THICK_BORDER


def get_wb_ws():
    if os.path.exists(FILE):
        wb = load_workbook(FILE)
        ws = wb.active
    else:
        wb = Workbook()
        ws = wb.active
        ws.title = "Pengeluaran"
    return wb, ws


# ================= LAYOUT =================
def init_layout(ws):
    # UPDATE DATA
    ws.merge_cells("B2:D2")
    ws["B2"] = "UPDATE DATA"
    ws["B2"].font = BOLD
    ws["B2"].alignment = CENTER

    ws["B3"], ws["C3"], ws["D3"] = "Kode Produk", "Nama Produk", "Harga"
    for col in ["B", "C", "D"]:
        ws[f"{col}3"].font = BOLD
        ws[f"{col}3"].alignment = CENTER

    apply_border(ws, 2, 3, 2, 4)

    # HISTORY
    ws.merge_cells("F2:I2")
    ws["F2"] = "HISTORY"
    ws["F2"].font = BOLD
    ws["F2"].alignment = CENTER

    ws["F3"], ws["G3"], ws["H3"], ws["I3"] = "Tanggal", "Kode", "Nama Produk", "Harga"
    for col in ["F", "G", "H", "I"]:
        ws[f"{col}3"].font = BOLD
        ws[f"{col}3"].alignment = CENTER

    apply_border(ws, 2, 3, 6, 9)


# ================= UPDATE DATA =================
def sync_products(products):
    wb, ws = get_wb_ws()
    init_layout(ws)

    for r in ws["B4:D1000"]:
        for c in r:
            c.value = None
            c.border = None

    row = 4
    for code, name, price in products:
        ws[f"B{row}"] = code
        ws[f"C{row}"] = name
        ws[f"D{row}"] = f"Rp {price:,}".replace(",", ".")
        ws[f"D{row}"].alignment = RIGHT

        apply_border(ws, row, row, 2, 4)
        row += 1

    auto_adjust_column_width(ws, 2, 4)

    try:
        wb.save(FILE)
    except PermissionError:
        print("Tutup file Excel terlebih dahulu.")


# ================= HISTORY =================
def sync_history(history):
    wb, ws = get_wb_ws()
    init_layout(ws)

    for r in ws["F4:I5000"]:
        for c in r:
            c.value = None
            c.border = None

    row = 4
    current_month = ""
    total = 0
    start_table_row = row

    for date, code, name, price in history:
        month = date[3:]

        if month != current_month:
            if current_month:
                ws[f"H{row}"] = "TOTAL"
                ws[f"I{row}"] = f"Rp {total:,}".replace(",", ".")
                ws[f"H{row}"].font = BOLD
                ws[f"I{row}"].font = BOLD
                ws[f"I{row}"].alignment = RIGHT

                apply_border(ws, start_table_row, row, 6, 9)
                row += 3

            current_month = month
            total = 0
            start_table_row = row

        ws[f"F{row}"] = date
        ws[f"G{row}"] = code
        ws[f"H{row}"] = name
        ws[f"I{row}"] = f"Rp {price:,}".replace(",", ".")
        ws[f"I{row}"].alignment = RIGHT

        row += 1
        total += price

    if current_month:
        ws[f"H{row}"] = "TOTAL"
        ws[f"I{row}"] = f"Rp {total:,}".replace(",", ".")
        ws[f"H{row}"].font = BOLD
        ws[f"I{row}"].font = BOLD
        ws[f"I{row}"].alignment = RIGHT
        apply_border(ws, start_table_row, row, 6, 9)

    auto_adjust_column_width(ws, 6, 9)

    try:
        wb.save(FILE)
    except PermissionError:
        print("Tutup file Excel terlebih dahulu.")
