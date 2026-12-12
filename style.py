# style.py
import tkinter as tk
import customtkinter as ctk

ctk.set_appearance_mode("dark")     # "light" / "dark" / "system"
ctk.set_default_color_theme("blue") # bisa "green", "dark-blue"


# ===== KONFIGURASI STYLE TOMBOL =====
# BTN_WIDTH = 15
BTN_FONT = ("Arial", 13, "bold")
BTN_PADX = 5
BTN_PADY = 5



def background(parent):
    tk.Frame(
    parent,
    bg="#f5f5f5",
    padx=20,
    pady=15,
    bd=2,
    relief="ridge"
)
    
# ==============CustomTkinter==============

class CTKMainTitle(ctk.CTkLabel):
    def __init__(self, parent, text, size):
        super().__init__(
            parent,
            text=text,
            font=("Arial", size, "bold")
        )
        self.pack(pady=(20, 10))


def CTKcreate_button(parent, width, text, command):
    """
    Membuat tombol standar aplikasi (modern biru)
    """
    return ctk.CTkButton(
        master=parent,
        text=text,
        width=width,
        height=30,
        corner_radius=10,
        font=BTN_FONT,
        fg_color="#2d70d4",        # biru utama
        hover_color="#64a4fd",     # biru hover
        text_color="#FFFFFF",
        command=command
    )

def center_popup(popup, parent):
    popup.update_idletasks()

    parent_x = parent.winfo_x()
    parent_y = parent.winfo_y()
    parent_w = parent.winfo_width()
    parent_h = parent.winfo_height()

    popup_w = popup.winfo_width()
    popup_h = popup.winfo_height()

    x = parent_x + (parent_w // 2) - (popup_w // 2)
    y = parent_y + (parent_h // 2) - (popup_h // 2)

    popup.geometry(f"+{x}+{y}")


# ==============Tkinter==============
def main_tittle(parent, tittle):
    tk.Label(parent, text=tittle,
    font=("Arial", 18, "bold"))\
        .pack(pady=20)

def create_button(parent, width, text, command):
    """
    Membuat tombol standar aplikasi
    """
    return tk.Button(
        parent,
        text=text,
        width=width,
        font=BTN_FONT,
        command=command
    )

def custom_warning(parent, title, message):
    win = tk.Toplevel(parent)
    win.title(title)
    win.geometry("300x150")
    win.resizable(False, False)
    win.grab_set()  # modal

    # ===== Layout =====
    frame = tk.Frame(win, padx=20, pady=20)
    frame.pack(expand=True, fill="both")

    tk.Label(
        frame,
        text="⚠",
        font=("Arial", 24)
    ).grid(row=0, column=0, padx=10)

    tk.Label(
        frame,
        text=message,
        font=("Arial", 11),
        wraplength=200,
        justify="left"
    ).grid(row=0, column=1)

    tk.Button(
        frame,
        text="OK",
        width=10,
        command=win.destroy
    ).grid(row=1, column=0, columnspan=2, pady=15)
