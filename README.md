# SIPADI Surade — Prototipe penelitian

Aplikasi memakai model asli `model_surade.joblib` dari ZIP hasil Google Colab, tanpa training ulang. Data CSV diambil dari Train_Raw dan Test_Raw file splitting. Hasil evaluasi disalin dari ZIP bukti pengguna.

## Menjalankan pada Windows (PowerShell / terminal Antigravity)
Gunakan Python 3.11 atau 3.12 (direkomendasikan 3.12). Buka folder yang berisi app.py.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe verify_model.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Jika hanya Python 3.11 tersedia, gunakan `py -3.11` pada perintah pertama. Buka http://localhost:8501. Ctrl+C untuk berhenti. Tidak perlu aktivasi virtual environment.

## Demo
Menu Prediksi produksi -> pilih tahun akhir periode dan MT1/MT2 -> pilih tahun contoh -> edit nilai kondisi pertanian tiap desa -> Submit Prediksi -> unduh hasil. Default input berasal dari data historis dan bukan data realtime. Untuk mereproduksi pengujian, pilih tahun tujuan dan tahun contoh 2026 serta MT1; jangan mengubah nilai. Estimasi skala Excel sekitar 2965.3723.

## Catatan metodologi
Model mengestimasi produktivitas skala asli per desa, lalu produksi dihitung luas tanam * prediksi / 10 dan dijumlahkan. Satuan belum terkonfirmasi; angka produksi tidak boleh diklaim sebagai ton tervalidasi. Tahun bukan fitur model. Luas tanam adalah proksi luas panen. Cakupan 12 desa perlu dipastikan; data cuaca dan agronomi untuk musim mendatang adalah estimasi pengguna. Kategori baru diabaikan oleh encoder dan ditandai; input di luar rentang latih diperingatkan. Pengujian agregat hanya 4 musim, potensi data berulang perlu validasi. Jangan memuat model joblib dari sumber tak tepercaya.

Model asli dibuat dengan scikit-learn 1.6.1; aplikasi mewajibkan versi itu. Pemeriksaan lokal penyusun berhasil mereproduksi 48 prediksi dalam lingkungan scikit-learn 1.8.0 dengan peringatan kompatibilitas; runtime Streamlit belum diuji karena tidak terpasang di lingkungan penyusun. Jalankan verify_model.py pada lingkungan sesuai requirements.
