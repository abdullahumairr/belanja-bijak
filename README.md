# BelanjaBijak — Verifikasi Klaim Greenwashing & Kelayakan Daur Ulang Kemasan

Aplikasi web berbasis **Streamlit** dan **Google Gemini Multimodal Vision** untuk memindai label kemasan produk harian secara langsung—mendeteksi indikasi _greenwashing_, menilai kelayakan daur ulang kemasan, memverifikasi izin edar serta sertifikasi di Indonesia, dan merekomendasikan alternatif lokal yang lebih ramah lingkungan.

🔗 **Live Demo:** [belanja-bijak.streamlit.app](https://belanja-bijak.streamlit.app)

---

## Fitur Utama

- **Pemindaian Kemasan End-to-End Multimodal Vision**  
  Membaca teks kecil pada kemasan, klaim pemasaran, ikon visual, nomor izin edar, hingga simbol daur ulang langsung dari foto unggahan maupun kamera perangkat tanpa _pipeline_ OCR/Regex manual yang rentan salah baca.
- **Audit Berbasis Rubrik Terukur (Skor 0–100)**  
  Penilaian dihitung secara konsisten dari 4 komponen objektif:
  1. **Kejujuran Klaim vs Bukti (0–35):** Membedakan produk konvensional yang jujur dari klaim hijau samar maupun _greenwashing_ aktif.
  2. **Material & Kode Daur Ulang Kemasan (0–30):** Identifikasi simbol resin plastik (`#1 PET` hingga `#7 OTHER`), kemasan guna ulang (_returnable_), galon sekali pakai, maupun kemasan _multilayer_ sulit daur ulang.
  3. **Transparansi Bahan Aktif (0–20):** Evaluasi keterbukaan komposisi dan dampak lingkungan bahan aktif sesuai regulasi pelabelan Indonesia.
  4. **Legalitas & Sertifikasi (0–15):** Deteksi nomor izin edar **BPOM**, **KEMENKES RI PKD**, **SNI**, **Halal Indonesia (BPJPH)**, serta sertifikasi ekolabel resmi (_Ekolabel Indonesia, FSC, RSPO_).
- **Rekomendasi Alternatif Lokal Kondisional**  
  Menampilkan 2–3 saran produk alternatif lokal Indonesia (kemasan isi ulang, guna ulang, atau formulasi ramah lingkungan) lengkap dengan pratinjau foto kemasan yang diambil secara paralel khusus untuk produk dengan skor di bawah **75**.
- **Arsitektur Cepat & Auto-Fallback Model**  
  Menggunakan `gemini-3.5-flash-lite` sebagai model utama berlatensi rendah dengan cadangan otomatis (`gemini-3.6-flash`, `gemini-3.1-flash-lite`, `gemini-3.8-flash`) serta validasi skema terstruktur menggunakan **Pydantic**.

---

## Klasifikasi Vonis & Skor

| Rentang Skor | Status Keamanan                 | Sub-Kategori                                                                                 |  Rekomendasi Alternatif  |
| :----------: | :------------------------------ | :------------------------------------------------------------------------------------------- | :----------------------: |
| **75 – 100** | **AMAN & MUDAH DIDAUR ULANG**   | _Ramah Lingkungan & Daur Ulang_ (86–100) atau _Jujur & Kemasan Daur Ulang_ (75–85)           |    Tidak ditampilkan     |
| **50 – 74**  | **WASPADA KEMASAN / KLAIM SAMAR** | _Jujur, Kemasan Sulit Didaur Ulang_ (55–69) atau _Klaim Hijau Tanpa Bukti Cukup_           | Ditampilkan (2–3 produk) |
|  **0 – 49**  | **TERINDIKASI GREENWASHING**    | _Greenwashing Aktif_                                                                         | Ditampilkan (2–3 produk) |

---

## Struktur Proyek

```text
belanja-bijak/
├── .streamlit/
│   ├── config.toml          # Konfigurasi tema & server Streamlit
│   └── secrets.toml         # Penyimpanan lokal GEMINI_API_KEY (diabaikan Git)
├── src/
│   ├── ai_service.py        # Integrasi Gemini API, optimasi latensi & auto-fallback
│   ├── image_utils.py       # Pra-pemrosesan gambar (EXIF/resize) & fetch gambar paralel
│   ├── prompts.py           # System instruction & rubrik audit greenwashing + daur ulang
│   ├── schemas.py           # Skema Pydantic & kalkulasi skor deterministik
│   └── styles.py            # Komponen antarmuka HTML/CSS kustom
├── app.py                   # Entry point utama aplikasi Streamlit
├── requirements.txt         # Daftar dependensi Python
└── README.md                # Dokumentasi proyek
```

---

## Cara Menjalankan di Komputer Lokal

### 1. Kloning Repositori

```bash
git clone [https://github.com/abdullahumairr/belanja-bijak.git](https://github.com/abdullahumairr/belanja-bijak.git)
cd belanja-bijak
```

### 2. Buat Virtual Environment & Install Dependensi

```bash
python -m venv venv
# Windows (Git Bash / PowerShell):
source venv/Scripts/activate
# macOS / Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

### 3. Konfigurasi Gemini API Key

Dapatkan API key gratis melalui [Google AI Studio](https://aistudio.google.com/), lalu pilih salah satu cara berikut:

- **Cara A — File Secrets Lokal (Direkomendasikan):**  
  Buat file `.streamlit/secrets.toml` dan isi dengan:
  ```toml
  GEMINI_API_KEY = "AIzaSy..."
  ```
- **Cara B — Input Langsung di Aplikasi:**  
  Buka panel sidebar kiri saat aplikasi berjalan dan tempelkan kunci API pada kolom **Kunci API Layanan**.

### 4. Jalankan Aplikasi

```bash
streamlit run app.py
```

Aplikasi akan terbuka otomatis di browser pada alamat `http://localhost:8501`.

---

## Catatan Keamanan

Pastikan file `.streamlit/secrets.toml` selalu terdaftar di dalam `.gitignore` agar kunci API tidak ikut terunggah ke repositori publik. Untuk _deployment_ di **Streamlit Community Cloud**, masukkan `GEMINI_API_KEY` melalui menu **App Settings → Secrets**.

---

## Tim Pengembang

**Kelompok 6 — S1 Sistem Informasi, FMIPA Universitas Negeri Semarang (UNNES)**  
_Road to AIDeaNation BRIN 2027 — AI for Sustainable Future_

- **Abdullah Umair** — Project Manager & AI Engineer
- **Hydegawa Dkautsar** — System Architect
- **Aulia Rahma Adissa** — Problem & Policy Researcher
- **Wiesyellena Lidia Adoe** — User Validation Lead