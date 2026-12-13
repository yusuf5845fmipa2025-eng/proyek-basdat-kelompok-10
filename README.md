# Dashboard Analitik ClassicModels dan Employees

Dashboard interaktif berbasis Streamlit yang menganalisis dua database MySQL: **ClassicModels** (penjualan) dan **Employees** (SDM). Seluruh angka berasal dari query langsung ke MySQL dan berubah mengikuti filter.

Tugas Akhir Basis Data, Statistika UNY. Kelompok 10 (Kelas G): Yusuf Rahmad Nur Utama, Mutia Rizki Hidayah, Shofiyandita Agatha Maharani, Dina Wardani.

## Prasyarat

- Python 3.9 atau lebih baru
- XAMPP (MySQL/MariaDB) aktif di `localhost:3306`
- Database `classicmodels` dan `employees` sudah diimpor (lihat `database/petunjuk_import_database.md`)

## Instalasi

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

## Konfigurasi database

Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, lalu isi:

```toml
[mysql_classicmodels]
host = "localhost"
port = 3306
database = "classicmodels"
username = "root"
password = ""

[mysql_employees]
host = "localhost"
port = 3306
database = "employees"
username = "root"
password = ""
```

Nama bagian harus persis seperti di atas. Jangan membagikan `secrets.toml`.

## Menjalankan

Nyalakan MySQL di XAMPP, lalu:

```bash
streamlit run app.py
```

Buka `http://localhost:8501`. Pilih dashboard dari portal atau sidebar, atur filter (pada Employees, tekan **Terapkan Filter**), dan klik **Muat Ulang Data** bila isi database berubah.

## Struktur

```
app.py                  portal utama
db.py                   koneksi dan cache
pages/1_ClassicModels.py
pages/2_Employees.py
sql/eksplorasi.sql      query verifikasi angka
requirements.txt
```

## Catatan penting

- Employees hanya memakai catatan aktif (`to_date = '9999-01-01'`) agar pegawai tidak terhitung ganda. Masa kerja dan usia dihitung sampai tanggal cut-off database.
- Profit Bersih pada ClassicModels adalah laba kotor, dan pesanan Cancelled ikut terhitung selama filter status tidak diubah.
- Jika muncul pesan konfigurasi tidak ditemukan, periksa nama bagian di `secrets.toml`. Jika gagal terhubung, pastikan MySQL di XAMPP aktif.
