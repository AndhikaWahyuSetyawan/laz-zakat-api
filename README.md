# LAZ Zakat & Infak RESTful API (`laz-zakat-api`)

RESTful API untuk pengelolaan data donatur dan pencatatan transaksi penerimaan **Zakat** & **Infak** pada **Lembaga Amil Zakat (LAZ)**. Proyek ini dibuat sebagai tugas akhir / UAS dengan arsitektur *monolith* menggunakan **FastAPI**, **SQLAlchemy**, dan **MariaDB 11** yang dijalankan dengan **Docker Compose**.

## Identitas Mahasiswa

* **Nama:** Andhika Wahyu Setyawan
* **NIM:** 202414001

---

## Tech Stack

* **Backend Framework:** Python, FastAPI
* **ORM:** SQLAlchemy
* **Database:** MariaDB 11
* **Containerization:** Docker & Docker Compose
* **API Documentation:** OpenAPI (`openapi.json`) / Swagger UI (`/docs`)
* **API Testing:** Postman

---

## Fitur & Endpoint Utama

### 1. Donatur

| Method | Endpoint | Deskripsi |
| :--- | :--- | :--- |
| `POST` | `/api/donatur` | Menambahkan data donatur baru |
| `GET` | `/api/donatur` | Mengambil daftar seluruh donatur |
| `GET` | `/api/donatur/{id}` | Mengambil detail donatur beserta riwayat transaksinya |

### 2. Penerimaan (Zakat & Infak)

| Method | Endpoint | Deskripsi |
| :--- | :--- | :--- |
| `POST` | `/api/penerimaan` | Mencatat transaksi penerimaan baru (dilengkapi validasi input, mengembalikan `422` jika tidak valid dan `201` jika berhasil) |
| `GET` | `/api/penerimaan` | Mengambil daftar penerimaan dengan dukungan filter |
| `GET` | `/api/penerimaan/{identifier}` | Mengambil detail penerimaan berdasarkan `id` numerik maupun `ref_number` |
| `PUT` | `/api/penerimaan/{id}` | Mengoreksi data transaksi (mis. `keterangan`) sebelum diverifikasi |
| `DELETE` | `/api/penerimaan/{id}` | Membatalkan transaksi secara *soft delete* (`status: DIBATALKAN`, `is_deleted: true`) |

### 3. Laporan

| Method | Endpoint | Deskripsi |
| :--- | :--- | :--- |
| `GET` | `/api/laporan/ringkasan` | Menampilkan ringkasan `total_keseluruhan`, `total_transaksi_aktif`, dan `rincian_per_jenis` (`ZAKAT_FITRAH`, `ZAKAT_MAAL`, `INFAK_TERIKAT`, `INFAK_TIDAK_TERIKAT`) |

---

## Cara Menjalankan Proyek Secara Lokal

### Prasyarat

* Docker & Docker Compose terinstal (atau WSL + Docker Desktop di Windows)
* Git

### Langkah-langkah

1. **Clone repositori**

   ```bash
   git clone https://github.com/AndhikaWahyuSetyawan/laz-zakat-api.git
   cd laz-zakat-api
   ```

2. **Siapkan file environment (`.env`)** Salin file contoh `.env.example` menjadi `.env`, lalu sesuaikan kredensial jika diperlukan:

   ```bash
   cp .env.example .env
   ```

3. **Jalankan stack dengan Docker Compose**

   ```bash
   docker compose up -d --build
   ```

4. **Verifikasi container berjalan**

   ```bash
   docker compose ps
   ```

   Pastikan service `laz_mariadb` dan `laz_fastapi` berstatus aktif/running.

5. **Akses Dokumentasi Interaktif**

   * **Swagger UI:** <http://localhost:8000/docs>
   * **ReDoc:** <http://localhost:8000/redoc>
   * **OpenAPI Spec:** <http://localhost:8000/openapi.json> (juga tersedia sebagai file `openapi.json` di root repositori)

---

## Ringkasan Skenario Pengujian (Postman)

Pengujian API telah dilakukan secara menyeluruh melalui 10 langkah:

 1. `POST /api/donatur` — Membuat data donatur baru
 2. `GET /api/donatur` — Melihat daftar semua donatur
 3. `GET /api/donatur/{id}` — Melihat detail donatur + riwayat transaksi
 4. `POST /api/penerimaan` (negatif) — Uji validasi gagal (`422 Unprocessable Entity`)
 5. `POST /api/penerimaan` (positif) — Membuat transaksi penerimaan valid (`201 Created`)
 6. `GET /api/penerimaan` — Filter daftar penerimaan
 7. `GET /api/penerimaan/{identifier}` — Mengambil detail berdasarkan `id` (7a) dan `ref_number` (7b)
 8. `PUT /api/penerimaan/{id}` — Koreksi catatan/keterangan transaksi sebelum diverifikasi
 9. `DELETE /api/penerimaan/{id}` — Pembatalan transaksi (*soft delete*)
10. `GET /api/laporan/ringkasan` — Verifikasi total penerimaan aktif dan rincian per jenis

---

## Catatan Keamanan

File `.env` tidak di-commit ke repositori dan sudah didaftarkan di `.gitignore`. Gunakan `.env.example` sebagai acuan konfigurasi.
