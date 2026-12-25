# 🤟 Bisindo - Deteksi Bahasa Isyarat

**Bisindo-DeteksiBahasaIsyarat** adalah sistem penerjemah dan deteksi **Bahasa Isyarat Indonesia (BISINDO)** secara *real-time* berbasis **Python**, **Flask**, **OpenCV**, dan **Convolutional Neural Network (CNN)**. Proyek ini dirancang untuk membantu menjembatani komunikasi inklusif bagi teman Tuli melalui pengenalan gestur tangan berbasis *Computer Vision*.

---

## ✨ Fitur Utama
* **Deteksi Bahasa Isyarat Real-Time:** Mengenali gestur tangan BISINDO secara langsung melalui kamera/webcam.
* **Antarmuka Web Interaktif:** Halaman web (`index.html`) yang terhubung dengan server lokal Flask (`app.py`).
* **Pemrosesan Frame Terstruktur:** Modul utilitas khusus (`frame_utils.py`) untuk *preprocessing* citra sebelum masuk ke model.
* **Unit Testing:** Dilengkapi file pengujian (`test_frame_utils.py`) untuk memverifikasi fungsi pemrosesan frame berjalan dengan baik.

---

## 🛠️ Teknologi yang Digunakan

| Komponen | Teknologi |
| :--- | :--- |
| **Bahasa Pemrograman** | Python |
| **Backend / Web Server** | Flask |
| **Computer Vision & AI** | OpenCV, TensorFlow / Keras (CNN) |
| **Frontend** | HTML |
| **Testing** | Pytest / Unittest |
| **Version Control** | Git & GitHub |

---

## 📂 Struktur Proyek

```text
Bisindo-DeteksiBahasaIsyarat/
├── app.py               # Server utama Flask & alur deteksi
├── frame_utils.py       # Utilitas pemrosesan frame gambar/kamera
├── index.html           # Antarmuka web pengguna
├── test_frame_utils.py  # Pengujian unit untuk frame_utils.py
└── README.md            # Dokumentasi proyek
