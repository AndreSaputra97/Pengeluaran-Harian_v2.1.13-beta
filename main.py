import os
import shutil
import tkinter as tk
from tkinter import messagebox, filedialog, ttk
from database import *
from scanner import scan_barcode
from mirror_excel import sync_products, sync_history
from config import DB_PATH, EXCEL_PATH
import cv2
import customtkinter as ctk
from style import   create_button,\
                    main_tittle,\
                    CTKMainTitle,\
                    CTKcreate_button,\
                    background,\
                    center_popup

ctk.set_appearance_mode("dark")     # "light" / "dark" / "system"
ctk.set_default_color_theme("blue") # bisa "green", "dark-blue"

EXCEL_PATH = APP_DIR / "pengeluaran.xlsx"

init_db()

try:
    sync_products(get_products())
    sync_history(get_history_grouped())
except Exception as e:
    print("Auto sync gagal:", e)

app = ctk.CTk()
app.geometry("600x450")
app.title("Pengeluaran Harian_v2.1.13-beta")


def sync_all():
    sync_products(get_products())
    sync_history(get_history_grouped())

def clear():
    for widget in app.winfo_children():
        widget.destroy()

def center_popup(popup, parent=app):
    popup.update_idletasks()

    parent_x = parent.winfo_x()
    parent_y = parent.winfo_y()
    parent_width = parent.winfo_width()
    parent_height = parent.winfo_height()

    popup_width = popup.winfo_width()
    popup_height = popup.winfo_height()

    x = parent_x + (parent_width // 2) - (popup_width // 2)
    y = parent_y + (parent_height // 2) - (popup_height // 2)

    popup.geometry(f"+{x}+{y}")


# ================= MAIN MENU =================
def main_menu():
    clear()
    # main_tittle(app, "Pengeluaran Harian")
    CTKMainTitle(app, "Pengeluaran Harian", 22)

    # frame = ctk.CTkFrame(app)
    # frame.pack(pady=20)

    # btn = ctk.CTkButton(master=app,text="CObain dulu", corner_radius=32, fg_color="#2d70d4", hover_color="#388bfd")
    # btn.place(relx=0.5, rely=0.5, anchor="center")

    menu_frame = ctk.CTkFrame(app, fg_color="transparent")
    menu_frame.place(relx=0.5, rely=0.5, anchor="center")

    CTKcreate_button(menu_frame, 120, "Input", input_menu).pack(pady=7)
    CTKcreate_button(menu_frame, 120, "History", history_menu).pack(pady=7)
    CTKcreate_button(menu_frame, 120, "Update Data", update_menu).pack(pady=7)
    CTKcreate_button(menu_frame, 120, "Download Data", download_excel).pack(pady=7)
    CTKcreate_button(menu_frame, 120, "Exit", app.quit).pack(pady=(20, 0))


# ================= INPUT MENU =================
def input_menu():
    clear()
    # main_tittle(app, "Input Data")
    CTKMainTitle(app, "Input Data", 20)

    menu_frame = ctk.CTkFrame(app, fg_color="transparent")
    menu_frame.place(relx=0.5, rely=0.5, anchor="center")

    # ===== BARIS ATAS (SCAN & TYPE) =====
    top_frame = ctk.CTkFrame(menu_frame, fg_color="transparent")
    top_frame.pack(pady=10)

    CTKcreate_button(top_frame, 90, "Scan", scan_menu)\
        .pack(side="left", padx=7)
    CTKcreate_button(top_frame, 90, "Type", type_menu)\
        .pack(side="left", padx=7)

    # ===== TOMBOL BAWAH =====
    CTKcreate_button(menu_frame, 160, "Back to Main Menu", main_menu)\
        .pack(pady=(10, 0))


# ================= SCAN =================
def scan_menu():
    code = scan_barcode()
    if not code:
        return

    product = get_product(code)

    popup = tk.Toplevel(app)
    popup.geometry("320x260")
    center_popup(popup)

    # ================= TITLE =================
    popup.title("Add Product" if not product else "Product Detail")

    tk.Label(
        popup,
        text="Add Product" if not product else "Product Detail",
        font=("Arial", 14, "bold")
    ).pack(pady=10)

    # ================= CODE =================
    tk.Label(
        popup,
        text=f"Kode Produk : {code}",
        font=("Arial", 10, "bold")
    ).pack(pady=5)

    # ================= NAME =================
    tk.Label(popup, text="Nama Produk").pack()
    name_var = tk.Entry(popup)
    name_var.pack()

    # ================= PRICE =================
    tk.Label(popup, text="Harga Produk").pack()
    price_var = tk.Entry(popup)
    price_var.pack()

    if product:
        name_var.insert(0, product[1])
        price_var.insert(0, product[2])

    # ================= SAVE =================
    def save():
        if not name_var.get() or not price_var.get():
            messagebox.showwarning("Warning", "Nama dan harga wajib diisi")
            return

        add_or_update_product(code, name_var.get(), int(price_var.get()))
        add_history(code, name_var.get(), int(price_var.get()))

        # 🔥 MIRROR KE EXCEL
        sync_all()
        popup.destroy()


    # ================= NAVIGATION =================
    nav = tk.Frame(popup)
    nav.pack(pady=15)

    create_button(nav, 10, "Simpan", save)\
        .grid(row=0, column=0, padx=10)
    create_button(nav, 10, "Batal", popup.destroy)\
        .grid(row=0, column=1, padx=10)


# ================= TYPE =================
def type_menu():
    popup = ctk.CTkToplevel(app)
    popup.title("Add Product")
    popup.geometry("300x360")
    popup.transient(app)
    popup.grab_set()
    center_popup(popup, app)

    # ===== CONTAINER =====
    frame = ctk.CTkFrame(popup, corner_radius=12)
    frame.pack(expand=True, fill="both", padx=15, pady=15)

    # ===== TITLE =====
    ctk.CTkLabel(
        frame,
        text="Add Product",
        font=("Arial", 16, "bold")
    ).pack(pady=(10, 15))

    # ===== KODE PRODUK =====
    ctk.CTkLabel(frame, text="Kode Produk").pack(anchor="w", padx=10)
    code_entry = ctk.CTkEntry(frame, height=34)
    code_entry.pack(fill="x", padx=10, pady=(0, 10))

    # ===== NAMA PRODUK =====
    ctk.CTkLabel(frame, text="Nama Produk").pack(anchor="w", padx=10)
    name_entry = ctk.CTkEntry(frame, height=34)
    name_entry.pack(fill="x", padx=10, pady=(0, 10))

    # ===== HARGA PRODUK =====
    ctk.CTkLabel(frame, text="Harga Produk").pack(anchor="w", padx=10)
    price_entry = ctk.CTkEntry(frame, height=34)
    price_entry.pack(fill="x", padx=10, pady=(0, 15))

    # ================= AUTO FILL =================
    def autofill(event=None):
        code = code_entry.get().strip()
        if not code:
            return

        product = get_product(code)
        if product:
            name_entry.delete(0, "end")
            name_entry.insert(0, product[1])

            price_entry.delete(0, "end")
            price_entry.insert(0, product[2])

    # Trigger saat pindah fokus
    name_entry.bind("<FocusIn>", autofill)
    price_entry.bind("<FocusIn>", autofill)


    # ================= SAVE =================
    def save():
        if not code_entry.get() or not name_entry.get() or not price_entry.get():
            messagebox.showwarning("Warning", "Semua field wajib diisi")
            return

        add_or_update_product(
            code_entry.get(),
            name_entry.get(),
            int(price_entry.get())
        )
        add_history(
            code_entry.get(),
            name_entry.get(),
            int(price_entry.get())
        )
        sync_all()
        popup.destroy()

    # ================= NAVIGATION =================
    btn = ctk.CTkFrame(popup, fg_color="transparent")
    btn.pack(pady=10)

    CTKcreate_button(btn, 90, "Simpan", save)\
        .pack(side="left", padx=7)
    CTKcreate_button(btn, 90, "Batal", popup.destroy)\
        .pack(side="left", padx=7)


# ================= HISTORY =================
def history_menu():
    clear()
    CTKMainTitle(app, "History Pengeluaran", 20)

    history = get_history_grouped()

    # ================= SCROLLABLE CONTENT =================
    container = ctk.CTkScrollableFrame(
        app,
        fg_color="transparent"
    )
    container.pack(fill="both", expand=True, padx=20, pady=10)

    if history:
        current_month = ""
        total_month = 0

        for date, code, name, price in history:
            month_year = date[3:]  # MM-YYYY

            # ===== GANTI BULAN =====
            if month_year != current_month:
                if current_month != "":
                    ctk.CTkLabel(
                        container,
                        text=f"TOTAL BULAN {current_month} : Rp {total_month:,}",
                        font=("Arial", 11, "bold"),
                        text_color="#3a7ff6"
                    ).pack(anchor="e", pady=(0, 10))

                current_month = month_year
                total_month = 0

                ctk.CTkLabel(
                    container,
                    text=f"Bulan {month_year}",
                    font=("Arial", 14, "bold")
                ).pack(anchor="w", pady=(10, 5))

                # ===== HEADER =====
                header = ctk.CTkFrame(container, fg_color="#2b2b2b")
                header.pack(fill="x", pady=(0, 3))

                ctk.CTkLabel(header, text="Tanggal", width=100, anchor="w").grid(row=0, column=0)
                ctk.CTkLabel(header, text="Kode", width=100, anchor="w").grid(row=0, column=1)
                ctk.CTkLabel(header, text="Nama Produk", width=200, anchor="w").grid(row=0, column=2)
                ctk.CTkLabel(header, text="Harga", width=120, anchor="e").grid(row=0, column=3)

            # ===== ROW DATA =====
            row = ctk.CTkFrame(container, fg_color="#1e1e1e")
            row.pack(fill="x", pady=1)

            ctk.CTkLabel(row, text=date, width=100, anchor="w").grid(row=0, column=0)
            ctk.CTkLabel(row, text=code, width=100, anchor="w").grid(row=0, column=1)
            ctk.CTkLabel(row, text=name, width=200, anchor="w").grid(row=0, column=2)
            ctk.CTkLabel(row, text=f"Rp {price:,}", width=120, anchor="e").grid(row=0, column=3)

            total_month += price

        # ===== TOTAL BULAN TERAKHIR =====
        ctk.CTkLabel(
            container,
            text=f"TOTAL BULAN {current_month} : Rp {total_month:,}",
            font=("Arial", 17, "bold"),
            text_color="#7dadff"
        ).pack(anchor="e", pady=(10, 20))

    else:
        ctk.CTkLabel(
            container,
            text="Belum ada data history",
            font=("Arial", 12)
        ).pack(pady=40)


    # ================= RESET HISTORY =================
    def reset_history_ui():
        popup = ctk.CTkToplevel(app)
        popup.title("Konfirmasi Reset")
        popup.geometry("400x150")
        popup.transient(app)
        popup.grab_set()

        center_popup(popup, app)
        
        ctk.CTkLabel(
            popup,
            text=(
                "Apakah anda yakin ingin mereset history?\n"
                "Mereset history akan menghapus semua data history."
            ),
            wraplength=350,
            justify="center",
            font=("Arial", 13)
        ).pack(pady=20)


        btn = ctk.CTkFrame(popup, fg_color="transparent")
        btn.pack(pady=10)

        def confirm():
            reset_history()
            # 🔥 KOSONGKAN EXCEL HISTORY
            sync_all()
            popup.destroy()
            history_menu()

        CTKcreate_button(btn, 90, "Ya", confirm)\
            .pack(side="left", padx=7)
        CTKcreate_button(btn, 90, "Batal", popup.destroy)\
            .pack(side="left", padx=7)
        
    # ================= NAVIGATION =================
    menu_frame = ctk.CTkFrame(app, fg_color="transparent")
    menu_frame.pack(pady=10)

    CTKcreate_button(menu_frame, 90, "Reset History", reset_history_ui)\
        .pack(side="left", padx=7)
    CTKcreate_button(menu_frame, 90, "Back", main_menu)\
        .pack(side="left", padx=7)



# ================= UPDATE DATA =================
def update_menu():
    clear()
    CTKMainTitle(app, "Update Data Produk", 20)

    frame = ctk.CTkFrame(app, fg_color="transparent")
    frame.pack(pady=10, fill="both", expand=True)

    columns = ("id", "nama", "harga")

    tree = ttk.Treeview(
        frame,
        columns=columns,
        show="headings",
        height=10
    )

    tree.heading("id", text="ID")
    tree.heading("nama", text="Nama Produk")
    tree.heading("harga", text="Harga")

    tree.column("id", width=60, anchor="center")
    tree.column("nama", width=220)
    tree.column("harga", width=140, anchor="e")

    tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)

    scrollbar = ttk.Scrollbar(
        frame,
        orient="vertical",
        command=tree.yview,
    )
    scrollbar.pack(side="right", fill="y", pady=10, padx=(0, 10))

    tree.configure(yscrollcommand=scrollbar.set)

    # ===== ISI DATA =====
    for p in get_products():
        tree.insert(
            "",
            "end",
            values=(p[0], p[1], f"Rp {p[2]:,}")
        )



    # ================= ADD PRODUCT =================
    def add_product():
        type_menu()

    # ================= EDIT PRODUCT =================
    def edit_product():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Pilih produk terlebih dahulu")
            return

        product = tree.item(selected)["values"]

        product_id = product[0]
        product_name = product[1]
        product_price = product[2].replace("Rp", "").replace(",", "").strip()


        popup = ctk.CTkToplevel(app)
        popup.title("Edit Product")
        popup.geometry("360x320")
        popup.transient(app)
        popup.grab_set()
        center_popup(popup, app)

        # ===== CONTAINER =====
        frame = ctk.CTkFrame(popup, corner_radius=12)
        frame.pack(expand=True, fill="both", padx=15, pady=15)

        # ===== TITLE =====
        ctk.CTkLabel(
            frame,
            text="Edit Produk",
            font=("Arial", 16, "bold")
        ).pack(pady=(10, 5))

        ctk.CTkLabel(
            frame,
            text=f"Kode Produk: {product[0]}",
            font=("Arial", 11, "bold"),
            text_color="#aaaaaa"
        ).pack(pady=(0, 15))

        # ===== FORM =====
        form = ctk.CTkFrame(frame, fg_color="transparent")
        form.pack(fill="x", padx=10)

        ctk.CTkLabel(form, text="Nama Produk").pack(anchor="w")
        name = ctk.CTkEntry(form, height=34)
        name.insert(0, product[1])
        name.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(form, text="Harga Produk").pack(anchor="w")
        price = ctk.CTkEntry(form, height=34)
        price.insert(0, product[2])
        price.pack(fill="x")

        # ===== SAVE ACTION =====
        def save():
            update_product(product[0], name.get(), int(price.get()))
            sync_all()
            popup.destroy()
            update_menu()

        # ===== BUTTON =====
        btn = ctk.CTkFrame(frame, fg_color="transparent")
        btn.pack(pady=20)

        CTKcreate_button(btn, 120, "Simpan", save)\
            .grid(row=0, column=0, padx=8)
        CTKcreate_button(btn, 120, "Batal", popup.destroy)\
            .grid(row=0, column=1, padx=8)


    # ================= DELETE PRODUCT =================
    def delete_product_ui():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Pilih produk terlebih dahulu")
            return

        product = tree.item(selected)["values"]

        product_id = product[0]
        product_name = product[1]
        product_price = product[2].replace("Rp", "").replace(",", "").strip()

        popup = ctk.CTkToplevel(app)
        popup.title("Konfirmasi Hapus")
        popup.geometry("300x150")
        popup.transient(app)
        popup.grab_set()
        center_popup(popup)

        ctk.CTkLabel(
            popup,
            text=f"Apakah anda yakin ingin menghapus produk?\n\n{product[1]}",
            wraplength=350,
            justify="center"
        ).pack(pady=20)

        btn = ctk.CTkFrame(popup, fg_color="transparent")
        btn.pack(pady=10)

        def confirm():
            delete_product(product[0])
            sync_all()
            popup.destroy()
            update_menu()

        # ================= NAVIGATION =================
        CTKcreate_button(btn, 90, "Ya", confirm)\
            .pack(side="left", padx=7)
        CTKcreate_button(btn, 90, "Batal", popup.destroy)\
            .pack(side="left", padx=7)


    # ================= BUTTON NAVIGATION =================
    menu_frame = ctk.CTkFrame(app, fg_color="transparent")
    menu_frame.pack(pady=10)

    # ===== BARIS ATAS (SCAN & TYPE) =====
    top_frame = ctk.CTkFrame(menu_frame, fg_color="transparent")
    top_frame.pack()

    CTKcreate_button(top_frame, 90, "Add Product", add_product)\
        .pack(side="left", padx=7)
    CTKcreate_button(top_frame, 90, "Edit Product", edit_product)\
        .pack(side="left", padx=7)
    CTKcreate_button(top_frame, 90, "Delete Product", delete_product_ui)\
        .pack(side="left", padx=7)

    # ===== TOMBOL BAWAH =====
    CTKcreate_button(menu_frame, 160, "Back to Main Menu", main_menu)\
        .pack(pady=(10, 0))
    
# ================= DOWNLOAD EXCEL =================
def download_excel():
    if not EXCEL_PATH.exists():
        error_popup = ctk.CTkToplevel(app)
        error_popup.title("Error")
        error_popup.geometry("360x160")
        error_popup.transient(app)
        error_popup.grab_set()
        center_popup(error_popup, app)

        ctk.CTkLabel(
            error_popup,
            text="File Excel belum tersedia.\nSilakan input data terlebih dahulu.",
            wraplength=320,
            justify="center",
            font=("Arial", 13)
        ).pack(pady=30)

        ctk.CTkButton(
            error_popup,
            text="OK",
            width=120,
            command=error_popup.destroy
        ).pack()

        return

    # ===== POPUP DOWNLOAD =====
    popup = ctk.CTkToplevel(app)
    popup.title("Download Data")
    popup.geometry("380x150")
    popup.transient(app)
    popup.grab_set()
    center_popup(popup, app)


    ctk.CTkLabel(
        popup,
        text="Download File Excel",
        font=("Arial", 16, "bold")
    ).pack(pady=(10, 8))

    ctk.CTkLabel(
        popup,
        text="Pilih lokasi penyimpanan file Excel",
        wraplength=320,
        justify="center",
        font=("Arial", 13)
    ).pack(pady=(0, 20))

    def save_to_location():
        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel File", "*.xlsx")],
            initialfile="pengeluaran.xlsx"
        )
        if path:
            try:
                shutil.copy(EXCEL_PATH, path)

                success = ctk.CTkToplevel(app)
                success.title("Berhasil")
                success.geometry("360x160")
                success.transient(app)
                success.grab_set()
                center_popup(success, app)

                ctk.CTkLabel(
                    success,
                    text=f"File berhasil disimpan di:\n{path}",
                    wraplength=320,
                    justify="center",
                    font=("Arial", 13)
                ).pack(pady=30)

                cmd = lambda: (
                        success.destroy(),
                        popup.destroy()
                    )
                CTKcreate_button(success, 140, "Ok", cmd).pack()

            except Exception as e:
                error = ctk.CTkToplevel(app)
                error.title("Error")
                error.geometry("360x160")
                error.transient(app)
                error.grab_set()
                center_popup(error, app)

                ctk.CTkLabel(
                    error,
                    text=str(e),
                    wraplength=320,
                    justify="center",
                    font=("Arial", 13)
                ).pack(pady=30)

                CTKcreate_button(error, 140, "Ok", error.destroy).pack()

    # ===== BUTTON =====
    btn = ctk.CTkFrame(popup, fg_color="transparent")
    btn.pack()

    CTKcreate_button(btn, 140, "Download", save_to_location)\
        .grid(row=0, column=0, padx=8)
    CTKcreate_button(btn, 140, "Batal", popup.destroy)\
        .grid(row=0, column=1, padx=8)


main_menu()
app.mainloop()
