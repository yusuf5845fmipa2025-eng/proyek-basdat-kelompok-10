import streamlit as st

st.set_page_config(page_title="Portal Dashboard Analitik", page_icon="📊", layout="wide")

# ================= IDENTITAS =================
KELOMPOK = "Kelompok 10"
KELAS = "Statistika G"
MATKUL = "Basis Data untuk Statistika"
DOSEN = "Thesa Adi Saputra Yusri M.Cs."
ANGGOTA = [
    ("1", "Yusuf Rahmad Nur Utama", "25031030016"),
    ("2", "Mutia Rizki Hidayat", "25031030021"),
    ("3", "Shofiyandita Agatha Maharani", "25031030023"),
    ("4", "Dina Wardani", "25031030104"),
]
# Nama section di .streamlit/secrets.toml
DB_CM = "mysql_classicmodels"
DB_EMP = "mysql_employees"
# =============================================

st.markdown("""
<style>
:root{--oren:#D97706; --oren-tua:#7C2D12; --krem2:#FEF3C7; --teks:#1F2937;
      --abu:#6B7280; --garis:#F59E0B;}
.block-container{padding-top:2.2rem; max-width:1200px;}
.judul{font-size:2.2rem; font-weight:800; color:var(--oren-tua); line-height:1.2;}
.sub{color:var(--abu); font-size:.95rem; margin:.3rem 0 1rem;}
.bagian{font-size:1.5rem; font-weight:800; color:var(--oren-tua); margin:1.4rem 0 .6rem;}
.garis{border:0; border-top:1px solid #E7DDC0; margin:1rem 0;}
.kpi{background:linear-gradient(135deg,#FFFFFF,#FEF3C7); border:1px solid var(--garis);
  border-radius:14px; padding:14px 16px; box-shadow:0 3px 10px rgba(217,119,6,.15); height:100%;}
.kpi .lab{font-size:.85rem; color:var(--teks);}
.kpi .val{font-size:1.9rem; font-weight:800; color:#111827; margin:.15rem 0 .4rem;}
.kpi .cat{display:inline-block; background:#FDE68A; color:var(--oren-tua);
  border-radius:999px; padding:2px 10px; font-size:.72rem; font-weight:700;}
div[data-testid="stVerticalBlockBorderWrapper"]{
  background:#FFFFFF; border:1px solid #F3D9A4 !important; border-radius:14px !important;
  box-shadow:0 2px 10px rgba(217,119,6,.10);}
div[data-testid="stVerticalBlockBorderWrapper"] h3{color:var(--oren-tua); font-size:1.15rem; font-weight:800;}
.isi{font-size:.9rem; color:var(--teks);}
.pill{display:inline-block; padding:2px 10px; margin:2px 3px 2px 0; border:1px solid var(--oren);
  color:var(--oren-tua); background:var(--krem2); border-radius:999px; font-size:.72rem; font-weight:600;}
table.ident{width:100%; border-collapse:collapse; margin-top:8px; font-size:.88rem;}
table.ident th{background:var(--krem2); color:var(--oren-tua); text-align:left; padding:6px 10px;}
table.ident td{padding:6px 10px; border-bottom:1px solid #F3D9A4;}
.side-label{color:var(--oren); font-size:.68rem; font-weight:700; letter-spacing:.08em;
  text-transform:uppercase; margin-top:10px;}
.side-isi{color:var(--teks); font-size:.85rem;}
</style>
""", unsafe_allow_html=True)


def angka(db_key, sql):
    """Ambil satu angka dari database lewat run_query di db.py."""
    try:
        from db import run_query
        v = run_query(sql, db_key).iloc[0, 0]
        return f"{int(v):,}".replace(",", ".")
    except Exception:
        return "-"


def kpi(kolom, label, nilai, catatan):
    kolom.markdown(f'<div class="kpi"><div class="lab">{label}</div>'
                   f'<div class="val">{nilai}</div><span class="cat">{catatan}</span></div>',
                   unsafe_allow_html=True)


# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown(f"""
    <div class="side-label">Kelompok</div><div class="side-isi">{KELOMPOK}</div>
    <div class="side-label">Mata kuliah</div><div class="side-isi">{MATKUL}</div>
    <div class="side-label">Dosen pengampu</div><div class="side-isi">{DOSEN}</div>
    """, unsafe_allow_html=True)
    st.divider()
    if st.button("🔄 Muat Ulang Data (Hapus Cache)", width="stretch"):
        st.cache_data.clear()
        st.rerun()

# ---------------- Judul ----------------
st.markdown('<div class="judul">📊 Portal Dashboard Analitik ClassicModels dan Employees</div>'
            '<div class="sub">Aplikasi dashboard interaktif berbasis Streamlit untuk menganalisis dua database '
            'MySQL: data penjualan (ClassicModels) dan data kepegawaian (Employees).</div>',
            unsafe_allow_html=True)

# ---------------- Tentang proyek + Identitas ----------------
kiri, kanan = st.columns(2)
with kiri:
    with st.container(border=True):
        st.markdown("### Tentang proyek")
        st.markdown('<div class="isi">Proyek ini mengubah data mentah di database menjadi informasi yang '
                    'mudah dibaca. Setiap dashboard menampilkan indikator utama (KPI), grafik interaktif, '
                    'tabel hasil query SQL, dan insight yang dihitung dari data. Semua angka berasal '
                    'langsung dari query ke MySQL dan ikut berubah saat filter digunakan.</div>',
                    unsafe_allow_html=True)
        st.markdown("**Fitur utama ClassicModels**")
        st.markdown(
            "- **6 KPI:** total penjualan, profit bersih, jumlah pesanan, rata-rata nilai pesanan, "
            "total pelanggan, rata-rata waktu kirim\n"
            "- **4 filter sidebar:** rentang tanggal transaksi, status pesanan, kategori produk, negara pelanggan\n"
            "- **Grafik:** batang per lini produk, garis tren bulanan, batang 10 negara teratas, "
            "dual-axis penjualan dan unit per negara, treemap Territory-Country-City\n"
            "- **Tabel:** 10 produk terlaris, ringkasan per territory dan city, data pesanan mentah\n"
            "- **3 insight** otomatis, audit data dan unduh CSV, kamus definisi KPI, "
            "dan tombol muat ulang data"
        )
        st.markdown("**Fitur utama Employees**")
        st.markdown(
            "- **6 KPI:** karyawan aktif, anggaran gaji tahunan, rata-rata gaji, rentang gaji, "
            "masa kerja, usia rata-rata\n"
            "- **4 filter sidebar:** departemen, jabatan, gender (M/F), rentang tahun rekrutmen\n"
            "- **Grafik:** batang per departemen, garis tren rekrutmen, batang per jabatan, "
            "dual-axis jumlah dan rata-rata gaji, box plot gaji, treemap Department-Title-Gender\n"
            "- **Tabel:** 10 gaji tertinggi, profil manajer, top 3 gaji per departemen (`DENSE_RANK`), "
            "ringkasan beban gaji (`HAVING`)\n"
            "- **3 insight** otomatis, audit data dan unduh CSV, kamus definisi KPI, "
            "dan tombol muat ulang data"
        )
        st.markdown('<div class="isi"><b style="color:#D97706">Teknologi:</b> Python, Streamlit, Plotly, '
                    'Pandas, SQLAlchemy + PyMySQL, MySQL.</div>', unsafe_allow_html=True)

with kanan:
    with st.container(border=True):
        st.markdown("### Identitas pengembang")
        baris = "".join(f"<tr><td>{n}</td><td>{nm}</td><td>{nim}</td></tr>" for n, nm, nim in ANGGOTA)
        st.markdown(f"""
        <div class="isi">
          <p><b>Kelompok:</b> {KELOMPOK}</p>
          <p><b>Kelas / Program studi:</b> {KELAS}</p>
          <p><b>Mata kuliah:</b> {MATKUL}</p>
          <p><b>Dosen pengampu:</b> {DOSEN}</p>
        </div>
        <table class="ident"><tr><th>No</th><th>Nama</th><th>NIM</th></tr>{baris}</table>
        """, unsafe_allow_html=True)

# ---------------- Dua database ----------------
st.markdown('<div class="bagian">Dua database yang dianalisis</div>', unsafe_allow_html=True)
d1, d2 = st.columns(2)

with d1:
    with st.container(border=True):
        st.markdown("### 🏎️ Database 1: ClassicModels")
        st.markdown('<div class="isi">Data penjualan perusahaan model kendaraan: pelanggan, pesanan, produk, '
                    'lini produk, dan pembayaran. Periode pesanan Januari 2003 sampai Mei 2005.</div>',
                    unsafe_allow_html=True)
        st.caption("Tabel utama: customers, orders, orderdetails, products, productlines, payments, offices.")
        st.markdown('<div class="isi"><b>Pertanyaan yang dijawab:</b> lini produk apa yang paling besar '
                    'kontribusinya, bagaimana tren penjualan per bulan, negara dan wilayah mana yang paling '
                    'berkontribusi, serta berapa profit dan waktu kirim rata-rata.</div>',
                    unsafe_allow_html=True)
        st.markdown('<span class="pill">6 KPI</span><span class="pill">4 filter sidebar</span>'
                    '<span class="pill">Treemap wilayah</span><span class="pill">Unduh CSV</span>',
                    unsafe_allow_html=True)
        a, b, c = st.columns(3)
        kpi(a, "Pesanan", angka(DB_CM, "SELECT COUNT(*) FROM orders"), "semua status")
        kpi(b, "Pelanggan", angka(DB_CM, "SELECT COUNT(*) FROM customers"), "terdaftar")
        kpi(c, "Produk", angka(DB_CM, "SELECT COUNT(*) FROM products"), "katalog")
        st.write("")
        st.page_link("pages/1_ClassicModels.py", label="Buka Dashboard ClassicModels", icon="🚀")

with d2:
    with st.container(border=True):
        st.markdown("### 👔 Database 2: Employees")
        st.markdown('<div class="isi">Data kepegawaian: profil karyawan, departemen, jabatan, manajer, dan '
                    'riwayat gaji. Dashboard hanya menghitung status aktif (to_date = 9999-01-01) agar tidak '
                    'terjadi perhitungan ganda.</div>', unsafe_allow_html=True)
        st.caption("Tabel utama: employees, departments, dept_emp, dept_manager, titles, salaries.")
        st.markdown('<div class="isi"><b>Pertanyaan yang dijawab:</b> departemen dan jabatan mana yang '
                    'terbesar, bagaimana tren rekrutmen, bagaimana sebaran gaji antar jabatan dan gender, '
                    'serta berapa beban anggaran gaji per departemen.</div>', unsafe_allow_html=True)
        st.markdown('<span class="pill">6 KPI</span><span class="pill">4 filter sidebar</span>'
                    '<span class="pill">Box plot gaji</span><span class="pill">DENSE_RANK</span>',
                    unsafe_allow_html=True)
        a, b, c = st.columns(3)
        kpi(a, "Pegawai tercatat", angka(DB_EMP, "SELECT COUNT(*) FROM employees"), "historis")
        kpi(b, "Pegawai aktif", angka(DB_EMP, "SELECT COUNT(DISTINCT emp_no) FROM dept_emp "
                                              "WHERE to_date = '9999-01-01'"), "to_date = 9999")
        kpi(c, "Departemen", angka(DB_EMP, "SELECT COUNT(*) FROM departments"), "unit kerja")
        st.write("")
        st.page_link("pages/2_Employees.py", label="Buka Dashboard Employees", icon="🚀")

# ---------------- Cara pakai ----------------
st.markdown('<hr class="garis">', unsafe_allow_html=True)
with st.container(border=True):
    st.markdown("### Cara menggunakan dashboard")
    st.markdown(
        "1. Pilih dashboard lewat tombol di atas atau menu **ClassicModels** dan **Employees** di sisi kiri.\n"
        "2. Ubah filter di sidebar, lalu KPI, grafik, dan tabel akan menyesuaikan.\n"
        "3. Buka tab **Analitik Detail** untuk grafik lanjutan dan tabel SQL, tab **Audit Data** untuk "
        "unduh CSV, atau tab **Definisi KPI** untuk penjelasan rumus.\n"
        "4. Arahkan kursor ke grafik untuk melihat angka rinci.\n"
        "5. Jika data tidak berubah setelah database diperbarui, klik **Muat Ulang Data** di sidebar."
    )