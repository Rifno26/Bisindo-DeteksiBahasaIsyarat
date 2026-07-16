from flask import Flask, render_template, Response, jsonify
import cv2
import numpy as np
import mediapipe as mp
from tensorflow.keras.models import load_model
import tensorflow as tf
import mysql.connector
import time
from datetime import datetime
import threading # <-- INI KUNCI RAHASIANYA

print("🚀 MEMULAI SERVER FLASK BISINDO...")

app = Flask(__name__)

# 1. KONEKSI KE DATABASE LARAGON
db = None
cursor = None
try:
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="db_bisindo"
    )
    cursor = db.cursor()
    print("[DATABASE] Berhasil terhubung ke Laragon MySQL!")
except mysql.connector.Error as err:
    print(f"[DATABASE ERROR] Gagal konek: {err}")

# 2. INISIALISASI AI & MODEL
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5,
)
mp_draw = mp.solutions.drawing_utils

model = load_model('../Models/model_bisindo_8kata.h5')
kelas_bisindo = ['Kata_Benar', 'Kata_Halo', 'Kata_Kamu', 'Kata_Kapan', 'Kata_Makan', 'Kata_Minum', 'Kata_Motor', 'Kata_TerimaKasih']

# --- VARIABEL GLOBAL UNTUK JEMBATAN THREAD ---
output_frame = None
lock = threading.Lock()
prediksi_saat_ini = "-"
akurasi_saat_ini = 0.0

kata_terakhir = ""
waktu_catat_terakhir = 0
jeda_waktu_detik = 2.0

# 3. JALUR 1: THREAD AI (Berpikir di Latar Belakang)
# 3. JALUR 1: THREAD AI (Berpikir di Latar Belakang)
def proses_ai_kamera():
    global output_frame, prediksi_saat_ini, akurasi_saat_ini, kata_terakhir, waktu_catat_terakhir
    
    # ---> TEMPEL DI SINI! <---
    model = load_model('../Models/model_bisindo_8kata.h5')
    
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)

    while True:
        ret, frame = cap.read()
        if not ret: continue
        
        frame = cv2.flip(frame, 1)
        clean_frame = frame.copy()
        h, w, c = frame.shape
        
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(img_rgb)
        
        if results.multi_hand_landmarks:
            x_min, y_min = w, h
            x_max, y_max = 0, 0
            
            for hand_landmarks in results.multi_hand_landmarks:
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                for lm in hand_landmarks.landmark:
                    x, y = int(lm.x * w), int(lm.y * h)
                    x_min, y_min = min(x_min, x), min(y_min, y)
                    x_max, y_max = max(x_max, x), max(y_max, y)
            
            padding = 20
            x_min, y_min = max(0, x_min - padding), max(0, y_min - padding)
            x_max, y_max = min(w, x_max + padding), min(h, y_max + padding)
            
            hand_crop = clean_frame[y_min:y_max, x_min:x_max]
            
            if hand_crop.size != 0:
                # Proses Gambar
                hand_crop_resized = cv2.resize(hand_crop, (64, 64))
                hand_crop_gray = cv2.cvtColor(hand_crop_resized, cv2.COLOR_BGR2GRAY)
                hand_crop_normalized = hand_crop_gray / 255.0
                img_array = hand_crop_normalized.reshape(1, 64, 64, 1)
                
                # AI Berpikir (Sekarang tidak akan bikin web macet!)
                prediksi = model(img_array, training=False).numpy()
                indeks_kelas = np.argmax(prediksi)
                nama_kelas = kelas_bisindo[indeks_kelas]
                akurasi = prediksi[0][indeks_kelas]
                
                if akurasi > 0.8:
                    cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), (0, 255, 0), 2)
                    cv2.putText(frame, f'{nama_kelas} ({akurasi*100:.1f}%)', (x_min, y_min - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                    
                    prediksi_saat_ini = nama_kelas
                    akurasi_saat_ini = float(akurasi * 100)
                    
                    # Simpan ke Database
                    waktu_sekarang = time.time()
                    if db and cursor:
                        if nama_kelas != kata_terakhir or (waktu_sekarang - waktu_catat_terakhir) > jeda_waktu_detik:
                            waktu_format = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            try:
                                sql = "INSERT INTO log_riwayat (waktu, kata, akurasi) VALUES (%s, %s, %s)"
                                cursor.execute(sql, (waktu_format, nama_kelas, float(akurasi * 100)))
                                db.commit()
                                print(f"[LARAGON] Tersimpan: {nama_kelas} ({akurasi*100:.1f}%)")
                            except mysql.connector.Error as err:
                                print(f"[DB ERROR] {err}")
                            
                            kata_terakhir = nama_kelas
                            waktu_catat_terakhir = waktu_sekarang
                else:
                    prediksi_saat_ini = "-"
                    akurasi_saat_ini = 0.0
        else:
            prediksi_saat_ini = "-"
            akurasi_saat_ini = 0.0
            cv2.putText(frame, 'Deteksi Tangan...', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Kunci frame agar bisa diambil oleh web
        with lock:
            output_frame = frame.copy()

# 4. JALUR 2: GENERATOR WEB (Fokus Streaming Saja)
def generate_frames():
    global output_frame
    while True:
        with lock:
            if output_frame is None:
                continue
            ret, buffer = cv2.imencode('.jpg', output_frame)
            frame_bytes = buffer.tobytes()
            
        yield (b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        # Beri jeda sedikit agar CPU tidak 100% 
        time.sleep(0.03) 

# --- ROUTES FLASK ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/get_data')
def get_data():
    riwayat_list = []
    try:
        if db and cursor:
            db.ping(reconnect=True)
            cursor.execute("SELECT kata, akurasi, waktu FROM log_riwayat ORDER BY id DESC LIMIT 5")
            riwayat = cursor.fetchall()
            for row in riwayat:
                riwayat_list.append({
                    "kata": row[0],
                    "akurasi": f"{row[1]:.1f}",
                    "waktu": row[2].strftime("%H:%M:%S")
                })
    except Exception as e:
        print(f"[GET_DATA ERROR] {e}")

    return jsonify({
        "prediksi": prediksi_saat_ini,
        "akurasi": akurasi_saat_ini,
        "riwayat": riwayat_list
    })
    
if __name__ == '__main__':
    # NYALAKAN THREAD AI SEBELUM FLASK JALAN
    t = threading.Thread(target=proses_ai_kamera, daemon=True)
    t.start()
    
    # Jalankan Flask (Matikan reloader agar thread tidak bentrok)
    app.run(debug=True, threaded=True, use_reloader=False)