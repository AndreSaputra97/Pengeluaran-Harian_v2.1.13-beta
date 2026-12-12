import os
import sys
import database

# Fungsi untuk mendapatkan path folder sementara PyInstaller
def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

# Tambahkan folder 'dll' (tempat DLL diekstrak) ke dalam PATH Windows
dll_directory = resource_path('dll')
os.environ['PATH'] = dll_directory + os.pathsep + os.environ['PATH']

# Jika menggunakan Python 3.8+, kita harus menggunakan os.add_dll_directory
if hasattr(os, 'add_dll_directory'):
    if os.path.exists(dll_directory):
        os.add_dll_directory(dll_directory)

import cv2
from pyzbar.pyzbar import decode
import database # Pastikan nama file database.py benar

def scan_barcode():
    # 1. Ambil index kamera terakhir dari database saat fungsi dipanggil
    camera_index = database.get_last_camera()
    
    cap = cv2.VideoCapture(camera_index)
    barcode_data = None

    while True:
        ret, frame = cap.read()
        
        # Validasi: Jika kamera tidak terbuka (misal kamera USB dilepas)
        if not ret:
            print(f"Kamera {camera_index + 1} tidak tersedia. Mencoba kamera default...")
            if camera_index != 0:
                camera_index = 0
                cap.release()
                cap = cv2.VideoCapture(camera_index)
                continue
            else:
                break

        # --- Overlay Teks Petunjuk ---
        instructions = "Tombol 1,2,3 : Ganti Kamera | Q : Keluar"
        text_info = f"Kamera Aktif: {camera_index + 1}"
        
        # Background hitam transparan untuk teks agar mudah dibaca (opsional)
        # 1. Buat overlay (copy dari frame asli)
        overlay = frame.copy()

        # 2. Gambar kotak melengkung (rounded rectangle) di overlay
        # Kita menggunakan garis tebal untuk sudut, lalu mengisi bagian dalamnya
        top_left = (5, 5)
        bottom_right = (635, 35)
        radius = 10
        color = (0, 0, 0) # Hitam

        # Fungsi menggambar rounded rect manual dengan OpenCV
        def draw_rounded_rect(img, tl, br, r, color, thickness):
            x1, y1 = tl
            x2, y2 = br
            # Mengisi 4 lingkaran di pojok
            cv2.circle(img, (x1 + r, y1 + r), r, color, thickness)
            cv2.circle(img, (x2 - r, y1 + r), r, color, thickness)
            cv2.circle(img, (x1 + r, y2 - r), r, color, thickness)
            cv2.circle(img, (x2 - r, y2 - r), r, color, thickness)
            # Mengisi 2 kotak tengah (horizontal dan vertikal)
            cv2.rectangle(img, (x1 + r, y1), (x2 - r, y2), color, thickness)
            cv2.rectangle(img, (x1, y1 + r), (x2, y2 - r), color, thickness)

        # Gambar kotak hitam penuh di layer overlay
        draw_rounded_rect(overlay, top_left, bottom_right, radius, color, -1)

        # 3. Alpha Blending (Transparansi)
        # alpha = tingkat transparansi (0.75 berarti kotak 25% transparan, 75% terlihat)
        alpha = 0.75  
        frame = cv2.addWeighted(overlay, 1 - alpha, frame, alpha, 0)

        # 4. Baru kemudian tampilkan teks di atas kotak transparan tersebut
        # Menampilkan Teks
        cv2.putText(frame, instructions, (15, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, text_info, (500, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 255, 150), 1)

        # Proses Scan Barcode
        for barcode in decode(frame):
            barcode_data = barcode.data.decode("utf-8")
            cap.release()
            cv2.destroyAllWindows()
            return barcode_data

        cv2.imshow("Scan Barcode", frame)
        
        # Logika Keyboard
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key in [ord('1'), ord('2'), ord('3')]:
            new_index = int(chr(key)) - 1
            if new_index != camera_index:
                # Update variable, tutup kamera lama, buka yang baru
                camera_index = new_index
                cap.release()
                cap = cv2.VideoCapture(camera_index)
                
                # 2. SIMPAN ke database setiap kali user menekan tombol ganti
                database.update_last_camera(camera_index)
                print(f"Pengaturan kamera disimpan: Index {camera_index}")

    cap.release()
    cv2.destroyAllWindows()
    return None