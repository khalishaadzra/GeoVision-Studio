# GeoVision Studio

GeoVision Studio adalah aplikasi visualisasi interaktif transformasi geometri berbasis **Computer Vision** dan **hand gesture recognition**. Sistem ini dikembangkan sebagai media pembelajaran visual untuk membantu memahami konsep **translasi, rotasi, dilatasi, dan refleksi** secara real-time menggunakan kamera.

Aplikasi ini memanfaatkan kamera sebagai input utama dan gerakan tangan pengguna sebagai media interaksi, sehingga proses belajar menjadi lebih intuitif dan mudah dipahami, khususnya untuk siswa tingkat **SMP**.

---

## ✨ Fitur Utama

- Visualisasi transformasi geometri 2D (Translasi, Rotasi, Dilatasi, Refleksi)
- Interaksi berbasis hand gesture (ibu jari dan telunjuk)
- Tampilan sistem koordinat kartesius dan grid
- Unggah objek gambar bebas
- Penghapusan latar belakang (*background removal*)
- Filter citra (Blur, Edge Detection, Threshold)
- Visualisasi real-time berbasis kamera (Augmented Reality)

---

## 🛠 Teknologi yang Digunakan

- Python
- OpenCV
- MediaPipe
- NumPy
- TensorFlow

---

## 📁 Struktur Folder



GeoVision-Studio/
├── uas_viskom.py
├── asset/
│ └── (gambar objek)
├── README.md


---

## ▶️ Cara Menjalankan Program

### 1. Persiapan Environment

Aktifkan virtual environment, kemudian install dependensi berikut:

```bash
pip install "numpy<2.0" mediapipe==0.10.14 tensorflow==2.16.1 opencv-python==4.9.0.80 protobuf==4.25.3

Dependensi sistem dikelola menggunakan file requirements.txt untuk memastikan konsistensi lingkungan pengembangan serta memudahkan replikasi sistem.

2. Menjalankan Aplikasi

Jalankan file utama:

python uas_viskom.py


Kamera akan aktif dan jendela aplikasi GeoVision Studio akan muncul.

🎮 Kontrol Aplikasi
Menu Transformasi

1 : Rotasi

2 : Translasi

3 : Dilatasi

4 : Refleksi

Kontrol Tambahan

U : Unggah gambar objek

F : Ganti filter citra

R : Reset transformasi

Q : Keluar dari aplikasi

Gesture

Gunakan ibu jari dan telunjuk

Jarak antar jari mengatur skala atau rotasi

Posisi tangan mengatur translasi dan refleksi

🎯 Tujuan Pengembangan

GeoVision Studio dikembangkan sebagai bagian dari tugas Ujian Akhir Semester mata kuliah Visi Komputer untuk menerapkan konsep pengolahan citra, hand tracking, augmented reality, dan transformasi geometri dalam satu sistem interaktif.

ℹ️ Catatan

Aplikasi ini direkomendasikan dijalankan pada perangkat dengan kamera yang berfungsi baik dan pencahayaan yang cukup agar deteksi gesture berjalan optimal.