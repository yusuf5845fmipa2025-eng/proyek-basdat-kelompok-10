import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from db import run_query

# ==============================================================================
# 1. KONFIGURASI HALAMAN & TATA LETAK TEMA KUNING / EMAS (KONTRAS TINGGI)
# ==============================================================================
st.set_page_config(
    page_title="Analitik SDM & Kompensasi Employees",
    page_icon="👔",
    layout="wide",
)
st.markdown(
    """
    <style>
        div.block-container {
            padding-top: 2.2rem;
            padding-bottom: 1.5rem;
        }
        /* Kartu KPI bernuansa kuning hangat dengan teks gelap kontras tinggi */
        div[data-testid="stMetric"] {
            background: linear-gradient(145deg, #FFFDF5 0%, #FEF3C7 100%);
            border: 1.5px solid #F59E0B;
            box-shadow: 0 4px 12px rgba(217, 119, 6, 0.14);
            padding: 14px 18px;
            border-radius: 12px;
        }
        /* Label KPI */
        div[data-testid="stMetricLabel"] p,
        div[data-testid="stMetricLabel"] label {
            color: #78350F !important;
            font-weight: 700 !important;
            font-size: 0.95rem !important;
        }
        /* Angka Utama KPI */
        div[data-testid="stMetricValue"] > div {
            font-size: 1.75rem !important;
            color: #111827 !important;
            font-weight: 800 !important;
            white-space: nowrap;
        }
        /* Lencana / Delta di bawah angka KPI */
        div[data-testid="stMetricDelta"] {
            background-color: #FDE68A;
            padding: 3px 10px;
            border-radius: 999px;
            width: fit-content;
            margin-top: 4px;
        }
        div[data-testid="stMetricDelta"] > div {
            font-size: 0.82rem !important;
            color: #78350F !important;
            font-weight: 600 !important;
        }
        /* Subheader bernuansa cokelat-emas gelap */
        h2, h3 {
            color: #78350F !important;
        }
        /* Kotak Insight (st.info) bernuansa kuning lembut */
        div[data-testid="stAlert"] {
            background-color: #FEF3C7 !important;
            border: 1px solid #FBBF24 !important;
            border-left: 5px solid #D97706 !important;
            border-radius: 10px;
        }
        div[data-testid="stAlert"] p {
            color: #1F2937 !important;
        }
        /* Tab aktif bernuansa kuning emas */
        button[data-baseweb="tab"][aria-selected="true"] {
            color: #B45309 !important;
            border-bottom-color: #D97706 !important;
            font-weight: 700 !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Palet gradasi kuning, emas, dan amber untuk seluruh grafik Plotly
YELLOW_PALETTE = [
    "#D97706",  # Amber 600
    "#F59E0B",  # Amber 500
    "#B45309",  # Amber 700
    "#FBBF24",  # Amber 400
    "#92400E",  # Amber 800
    "#EAB308",  # Yellow 500
    "#CA8A04",  # Yellow 600
    "#78350F",  # Amber 900
    "#FCD34D",  # Amber 300
    "#A16207",  # Yellow 700
]


# ==============================================================================
# 2. METADATA FILTER & TANGGAL CUT-OFF DATABASE (Q0)
# ==============================================================================
def load_employees_metadata():
    sql_meta = """
    SELECT
        MIN(YEAR(e.hire_date)) AS min_hire_year,
        MAX(YEAR(e.hire_date)) AS max_hire_year,
        (SELECT MAX(from_date) FROM salaries) AS db_cutoff_date,
        (SELECT COUNT(DISTINCT emp_no) FROM employees) AS total_historical_emp
    FROM employees e
    JOIN dept_emp de ON e.emp_no = de.emp_no AND de.to_date = '9999-01-01'
    """
    df_meta = run_query(sql_meta, db_key="mysql_employees")
    df_depts = run_query(
        "SELECT DISTINCT dept_name FROM departments ORDER BY dept_name",
        db_key="mysql_employees",
    )
    df_titles = run_query(
        "SELECT DISTINCT title FROM titles WHERE to_date = '9999-01-01' ORDER BY title",
        db_key="mysql_employees",
    )
    return df_meta.iloc[0], df_depts["dept_name"].tolist(), df_titles["title"].tolist()


meta_info, all_depts, all_titles = load_employees_metadata()
cutoff_date_str = str(pd.to_datetime(meta_info["db_cutoff_date"]).date())
total_historical_emp = int(meta_info["total_historical_emp"])

# ==============================================================================
# 3. HEADER DASHBOARD
# ==============================================================================
col_h1, col_h2 = st.columns([0.16, 0.84])
with col_h1:
    box_date = datetime.datetime.now().strftime("%d %B %Y")
    st.write(f"**Pembaruan terakhir:**  \n{box_date}")
with col_h2:
    st.markdown(
        "<h1 style='text-align:center; font-weight:bold; font-size:2.1rem; "
        "color:#78350F; margin-top:0; padding-top:0;'>"
        "👔 Dashboard Analitik SDM & Kompensasi Interaktif Employees</h1>",
        unsafe_allow_html=True,
    )
st.divider()

# ==============================================================================
# 4. SIDEBAR FILTER GLOBAL
# ==============================================================================
st.sidebar.header("🎛️ Filter Employees")

selected_depts = st.sidebar.multiselect(
    "Departemen (Department):", options=all_depts, default=all_depts
)
selected_titles = st.sidebar.multiselect(
    "Jabatan (Job Title):", options=all_titles, default=all_titles
)
selected_genders = st.sidebar.multiselect(
    "Gender (M / F):", options=["M", "F"], default=["M", "F"]
)

min_yr = int(meta_info["min_hire_year"])
max_yr = int(meta_info["max_hire_year"])
hire_range = st.sidebar.slider(
    "Rentang Tahun Rekrutmen (Hire Year):",
    min_value=min_yr,
    max_value=max_yr,
    value=(min_yr, max_yr),
)

st.sidebar.divider()
if st.sidebar.button("🔄 Muat Ulang Data (Hapus Cache)", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

st.sidebar.page_link(
    "app.py",
    label="Kembali ke Portal Utama",
    icon="🏠",
    use_container_width=True,
)

if not selected_depts or not selected_titles or not selected_genders:
    st.warning("⚠️ Pilih minimal satu Departemen, Jabatan, dan Gender pada sidebar.")
    st.stop()


# ==============================================================================
# 5. EKSEKUSI 10 KUERI SQL TERPISAH DI MYSQL (GRAIN AKTIF: to_date = '9999-01-01')
# ==============================================================================
def build_in_clause(prefix: str, values: list):
    placeholders = ", ".join([f":{prefix}_{i}" for i in range(len(values))])
    params = {f"{prefix}_{i}": val for i, val in enumerate(values)}
    return placeholders, params


def load_employees_analytics(depts, titles, genders, yr_start, yr_end, cutoff_str):
    dept_ph, dept_params = build_in_clause("dept", depts)
    title_ph, title_params = build_in_clause("title", titles)
    gender_ph, gender_params = build_in_clause("gender", genders)

    base_params = {
        **dept_params,
        **title_params,
        **gender_params,
        "yr_start": int(yr_start),
        "yr_end": int(yr_end),
        "cutoff_date": cutoff_str,
    }

    where_active = f"""
        WHERE de.to_date = '9999-01-01'
          AND t.to_date = '9999-01-01'
          AND s.to_date = '9999-01-01'
          AND d.dept_name IN ({dept_ph})
          AND t.title IN ({title_ph})
          AND e.gender IN ({gender_ph})
          AND YEAR(e.hire_date) BETWEEN :yr_start AND :yr_end
    """

    # Q1: Ringkasan 6 Kartu KPI Utama (JOIN, COUNT DISTINCT, SUM, AVG, MIN, MAX)
    sql_q1_kpi = f"""
    SELECT
        COUNT(DISTINCT e.emp_no) AS active_employees,
        COUNT(DISTINCT d.dept_no) AS active_departments,
        COALESCE(SUM(s.salary), 0) AS total_payroll,
        COALESCE(AVG(s.salary), 0) AS avg_salary,
        COALESCE(MIN(s.salary), 0) AS min_salary,
        COALESCE(MAX(s.salary), 0) AS max_salary,
        COALESCE(AVG(TIMESTAMPDIFF(YEAR, e.hire_date, :cutoff_date)), 0) AS avg_tenure_years,
        COALESCE(AVG(TIMESTAMPDIFF(YEAR, e.birth_date, :cutoff_date)), 0) AS avg_age_years,
        COALESCE(MIN(TIMESTAMPDIFF(YEAR, e.birth_date, :cutoff_date)), 0) AS min_age_years,
        COALESCE(MAX(TIMESTAMPDIFF(YEAR, e.birth_date, :cutoff_date)), 0) AS max_age_years
    FROM employees e
    JOIN dept_emp de ON e.emp_no = de.emp_no
    JOIN departments d ON de.dept_no = d.dept_no
    JOIN titles t ON e.emp_no = t.emp_no
    JOIN salaries s ON e.emp_no = s.emp_no
    {where_active}
    """

    # Q2: Jumlah Karyawan Aktif & Rata-rata Gaji per Departemen (JOIN, GROUP BY, ORDER BY)
    sql_q2_dept = f"""
    SELECT
        d.dept_name,
        COUNT(DISTINCT e.emp_no) AS jumlah_karyawan,
        SUM(s.salary) AS total_gaji,
        AVG(s.salary) AS rata_rata_gaji,
        MIN(s.salary) AS gaji_min,
        MAX(s.salary) AS gaji_max
    FROM employees e
    JOIN dept_emp de ON e.emp_no = de.emp_no
    JOIN departments d ON de.dept_no = d.dept_no
    JOIN titles t ON e.emp_no = t.emp_no
    JOIN salaries s ON e.emp_no = s.emp_no
    {where_active}
    GROUP BY d.dept_no, d.dept_name
    ORDER BY jumlah_karyawan DESC
    """

    # Q3: Tren Rekrutmen Tahunan & Pertumbuhan YoY (CTE + Window Function LAG)
    sql_q3_hire_yoy = f"""
    WITH yearly_hires AS (
        SELECT
            YEAR(e.hire_date) AS hire_year,
            COUNT(DISTINCT e.emp_no) AS jumlah_rekrutmen
        FROM employees e
        JOIN dept_emp de ON e.emp_no = de.emp_no
        JOIN departments d ON de.dept_no = d.dept_no
        JOIN titles t ON e.emp_no = t.emp_no
        JOIN salaries s ON e.emp_no = s.emp_no
        {where_active}
        GROUP BY YEAR(e.hire_date)
    )
    SELECT
        hire_year,
        jumlah_rekrutmen,
        LAG(jumlah_rekrutmen) OVER (ORDER BY hire_year) AS prev_year_hires,
        ROUND(
            ((jumlah_rekrutmen - LAG(jumlah_rekrutmen) OVER (ORDER BY hire_year))
            / NULLIF(LAG(jumlah_rekrutmen) OVER (ORDER BY hire_year), 0)) * 100,
            2
        ) AS yoy_growth_pct
    FROM yearly_hires
    ORDER BY hire_year ASC
    """

    # Q4: Distribusi Jabatan (Title) & Rata-rata Gaji (JOIN, GROUP BY, ORDER BY)
    sql_q4_title = f"""
    SELECT
        t.title,
        COUNT(DISTINCT e.emp_no) AS jumlah_karyawan,
        MIN(s.salary) AS gaji_min,
        AVG(s.salary) AS gaji_rata_rata,
        MAX(s.salary) AS gaji_max
    FROM employees e
    JOIN dept_emp de ON e.emp_no = de.emp_no
    JOIN departments d ON de.dept_no = d.dept_no
    JOIN titles t ON e.emp_no = t.emp_no
    JOIN salaries s ON e.emp_no = s.emp_no
    {where_active}
    GROUP BY t.title
    ORDER BY jumlah_karyawan DESC
    """

    # Q5: Hierarki SDM untuk Treemap (Department -> Title -> Gender)
    sql_q5_treemap = f"""
    SELECT
        d.dept_name,
        t.title,
        CASE WHEN e.gender = 'M' THEN 'Male (M)' ELSE 'Female (F)' END AS gender_label,
        COUNT(DISTINCT e.emp_no) AS jumlah_karyawan,
        SUM(s.salary) AS total_gaji
    FROM employees e
    JOIN dept_emp de ON e.emp_no = de.emp_no
    JOIN departments d ON de.dept_no = d.dept_no
    JOIN titles t ON e.emp_no = t.emp_no
    JOIN salaries s ON e.emp_no = s.emp_no
    {where_active}
    GROUP BY d.dept_name, t.title, e.gender
    ORDER BY total_gaji DESC
    """

    # Q6: Data Karyawan Aktif untuk Median, Box Plot & Filter Lokal Tabel Top Earners
    sql_q6_emp_active = f"""
    SELECT
        e.emp_no,
        CONCAT(e.first_name, ' ', e.last_name) AS nama_karyawan,
        e.gender,
        d.dept_name,
        t.title,
        s.salary,
        e.hire_date
    FROM employees e
    JOIN dept_emp de ON e.emp_no = de.emp_no
    JOIN departments d ON de.dept_no = d.dept_no
    JOIN titles t ON e.emp_no = t.emp_no
    JOIN salaries s ON e.emp_no = s.emp_no
    {where_active}
    """

    # Q7: Profil & Masa Jabatan Manajer Departemen (Multi-JOIN dept_manager)
    sql_q7_managers = f"""
    SELECT
        d.dept_name,
        dm.emp_no,
        CONCAT(e.first_name, ' ', e.last_name) AS nama_manajer,
        e.gender,
        dm.from_date AS mulai_menjabat,
        CASE
            WHEN dm.to_date = '9999-01-01' THEN 'Aktif Saat Ini'
            ELSE CAST(dm.to_date AS CHAR)
        END AS status_jabatan,
        TIMESTAMPDIFF(
            YEAR,
            dm.from_date,
            CASE WHEN dm.to_date = '9999-01-01' THEN :cutoff_date ELSE dm.to_date END
        ) AS lama_menjabat_tahun,
        s.salary AS gaji_terakhir
    FROM dept_manager dm
    JOIN employees e ON dm.emp_no = e.emp_no
    JOIN departments d ON dm.dept_no = d.dept_no
    LEFT JOIN salaries s ON dm.emp_no = s.emp_no AND s.to_date = '9999-01-01'
    WHERE d.dept_name IN ({dept_ph})
    ORDER BY d.dept_name, dm.from_date DESC
    """

    # Q8: Peringkat Top 3 Peraih Gaji per Departemen (Window Function DENSE_RANK)
    sql_q8_rank_dept = f"""
    WITH ranked_salaries AS (
        SELECT
            d.dept_name,
            e.emp_no,
            CONCAT(e.first_name, ' ', e.last_name) AS nama_karyawan,
            t.title,
            e.gender,
            s.salary,
            DENSE_RANK() OVER (
                PARTITION BY d.dept_name
                ORDER BY s.salary DESC
            ) AS peringkat_dept
        FROM employees e
        JOIN dept_emp de ON e.emp_no = de.emp_no
        JOIN departments d ON de.dept_no = d.dept_no
        JOIN titles t ON e.emp_no = t.emp_no
        JOIN salaries s ON e.emp_no = s.emp_no
        {where_active}
    )
    SELECT
        dept_name,
        peringkat_dept,
        emp_no,
        nama_karyawan,
        title,
        gender,
        salary
    FROM ranked_salaries
    WHERE peringkat_dept <= 3
    ORDER BY dept_name, peringkat_dept, salary DESC
    """

    # Q9: Audit Departemen dengan Beban Gaji Besar (GROUP BY + HAVING)
    sql_q9_having_budget = f"""
    SELECT
        d.dept_name,
        COUNT(DISTINCT e.emp_no) AS jumlah_karyawan,
        SUM(s.salary) AS total_beban_gaji,
        AVG(s.salary) AS rata_rata_gaji,
        MIN(s.salary) AS gaji_terendah,
        MAX(s.salary) AS gaji_tertinggi
    FROM employees e
    JOIN dept_emp de ON e.emp_no = de.emp_no
    JOIN departments d ON de.dept_no = d.dept_no
    JOIN titles t ON e.emp_no = t.emp_no
    JOIN salaries s ON e.emp_no = s.emp_no
    {where_active}
    GROUP BY d.dept_name
    HAVING SUM(s.salary) > 0
    ORDER BY total_beban_gaji DESC
    """

    df_q1 = run_query(sql_q1_kpi, db_key="mysql_employees", params=base_params)
    df_q2 = run_query(sql_q2_dept, db_key="mysql_employees", params=base_params)
    df_q3 = run_query(sql_q3_hire_yoy, db_key="mysql_employees", params=base_params)
    df_q4 = run_query(sql_q4_title, db_key="mysql_employees", params=base_params)
    df_q5 = run_query(sql_q5_treemap, db_key="mysql_employees", params=base_params)
    df_q6 = run_query(sql_q6_emp_active, db_key="mysql_employees", params=base_params)
    df_q7 = run_query(sql_q7_managers, db_key="mysql_employees", params=base_params)
    df_q8 = run_query(sql_q8_rank_dept, db_key="mysql_employees", params=base_params)
    df_q9 = run_query(sql_q9_having_budget, db_key="mysql_employees", params=base_params)

    return df_q1, df_q2, df_q3, df_q4, df_q5, df_q6, df_q7, df_q8, df_q9


(
    df_kpi,
    df_dept,
    df_hire_yoy,
    df_title,
    df_treemap_raw,
    df_emp_active,
    df_managers,
    df_rank_dept,
    df_having_budget,
) = load_employees_analytics(
    selected_depts,
    selected_titles,
    selected_genders,
    hire_range[0],
    hire_range[1],
    cutoff_date_str,
)

kpi_row = df_kpi.iloc[0]
active_emp = int(kpi_row["active_employees"])

# ==============================================================================
# 6. PERHITUNGAN & TAMPILAN 6 KARTU KPI (GRID 2 BARIS × 3 KOLOM AGAR UTUH)
# ==============================================================================
st.caption(
    f"📅 Cut-off Historis Database: **{cutoff_date_str}** | Rentang Rekrutmen: **{hire_range[0]} – {hire_range[1]}** | "
    "Catatan: Seluruh metrik SDM & kompensasi menyaring status aktif (`to_date = '9999-01-01'`) untuk mencegah *double counting* riwayat historis."
)

if active_emp == 0:
    retention_pct = 0.0
    total_payroll = 0.0
    avg_payroll_per_dept = 0.0
    avg_salary = 0.0
    median_salary = 0.0
    min_salary = 0.0
    max_salary = 0.0
    salary_spread = 0.0
    avg_tenure = 0.0
    avg_age = 0.0
    min_age = 0
    max_age = 0
else:
    retention_pct = (
        (active_emp / total_historical_emp * 100) if total_historical_emp > 0 else 0.0
    )
    total_payroll = float(kpi_row["total_payroll"])
    active_depts_cnt = int(kpi_row["active_departments"])
    avg_payroll_per_dept = (
        total_payroll / active_depts_cnt if active_depts_cnt > 0 else 0.0
    )
    avg_salary = float(kpi_row["avg_salary"])
    median_salary = float(df_emp_active["salary"].median())
    min_salary = float(kpi_row["min_salary"])
    max_salary = float(kpi_row["max_salary"])
    salary_spread = max_salary - min_salary
    avg_tenure = float(kpi_row["avg_tenure_years"])
    avg_age = float(kpi_row["avg_age_years"])
    min_age = int(kpi_row["min_age_years"])
    max_age = int(kpi_row["max_age_years"])

row1_k1, row1_k2, row1_k3 = st.columns(3)
row1_k1.metric(
    "👥 Total Karyawan Aktif",
    f"{active_emp:,} Orang",
    delta=f"Retensi: {retention_pct:.1f}% dari {total_historical_emp:,} historis",
    delta_color="off",
)
row1_k2.metric(
    "💰 Total Anggaran Gaji Tahunan",
    f"${total_payroll:,.0f}",
    delta=f"Rata-rata ${avg_payroll_per_dept:,.0f} / departemen",
    delta_color="off",
)
row1_k3.metric(
    "💵 Rata-rata Gaji (Average Salary)",
    f"${avg_salary:,.2f}",
    delta=f"Median gaji aktif: ${median_salary:,.2f}",
    delta_color="off",
)

row2_k1, row2_k2, row2_k3 = st.columns(3)
row2_k1.metric(
    "📊 Rentang Gaji (Min – Max)",
    f"${min_salary:,.0f} – ${max_salary:,.0f}",
    delta=f"Selisih (Salary Spread): ${salary_spread:,.0f}",
    delta_color="off",
)
row2_k2.metric(
    "⏳ Rata-rata Masa Kerja (Tenure)",
    f"{avg_tenure:.1f} Tahun",
    delta=f"Dihitung s.d. cut-off {cutoff_date_str}",
    delta_color="off",
)
row2_k3.metric(
    "🎂 Rata-rata Usia Karyawan",
    f"{avg_age:.1f} Tahun",
    delta=f"Rentang usia: {min_age} – {max_age} tahun",
    delta_color="off",
)

st.divider()

if active_emp == 0:
    st.warning("⚠️ Tidak ditemukan data karyawan aktif pada kombinasi filter yang dipilih.")
    st.stop()

# ==============================================================================
# 7. NAVIGASI TABS: RINGKASAN UTAMA VS ANALITIK DETAIL (GULIR)
# ==============================================================================
tab_exec, tab_detail = st.tabs(
    ["📊 Ringkasan Eksekutif", "🔍 Analitik Detail, Manajer & Audit SQL"]
)

# ------------------------------------------------------------------------------
# TAB 1: RINGKASAN EKSEKUTIF (NUANSA KUNING / EMAS — 3 GRAFIK SEJAJAR)
# ------------------------------------------------------------------------------
with tab_exec:
    r1_c1, r1_c2, r1_c3 = st.columns([0.34, 0.36, 0.30])

    with r1_c1:
        fig_bar_dept = px.bar(
            df_dept,
            x="dept_name",
            y="jumlah_karyawan",
            labels={"dept_name": "Departemen", "jumlah_karyawan": "Karyawan Aktif"},
            title="Jumlah Karyawan Aktif per Departemen",
            hover_data={"rata_rata_gaji": ":$,.2f", "total_gaji": ":$,.0f"},
            color_discrete_sequence=["#D97706"],
            template="plotly_white",
            height=330,
        )
        fig_bar_dept.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#FFFDF5",
            font=dict(color="#1F2937"),
            margin=dict(l=10, r=10, t=40, b=10),
        )
        st.plotly_chart(fig_bar_dept, use_container_width=True)

    with r1_c2:
        fig_line_hire = px.line(
            df_hire_yoy,
            x="hire_year",
            y="jumlah_rekrutmen",
            markers=True,
            labels={"hire_year": "Tahun Rekrutmen", "jumlah_rekrutmen": "Karyawan Aktif"},
            title="Tren Rekrutmen Karyawan per Tahun",
            hover_data=["yoy_growth_pct"],
            color_discrete_sequence=["#B45309"],
            template="plotly_white",
            height=330,
        )
        fig_line_hire.update_traces(
            line=dict(width=3, color="#B45309"),
            marker=dict(size=7, color="#F59E0B", line=dict(width=1.5, color="#78350F")),
        )
        fig_line_hire.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#FFFDF5",
            font=dict(color="#1F2937"),
            margin=dict(l=10, r=10, t=40, b=10),
        )
        st.plotly_chart(fig_line_hire, use_container_width=True)

    with r1_c3:
        title_sorted = df_title.sort_values("jumlah_karyawan", ascending=True)
        fig_title = px.bar(
            title_sorted,
            x="jumlah_karyawan",
            y="title",
            orientation="h",
            color="title",
            color_discrete_sequence=YELLOW_PALETTE,
            labels={"title": "", "jumlah_karyawan": "Karyawan Aktif"},
            title="Distribusi Karyawan per Jabatan (Title)",
            hover_data={"gaji_rata_rata": ":$,.2f"},
            template="plotly_white",
            height=330,
        )
        fig_title.update_layout(
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#FFFDF5",
            font=dict(color="#1F2937"),
            margin=dict(l=10, r=10, t=40, b=10),
        )
        st.plotly_chart(fig_title, use_container_width=True)

# ------------------------------------------------------------------------------
# TAB 2: ANALITIK DETAIL, FILTER LOKAL, INSIGHT & AUDIT DATA
# ------------------------------------------------------------------------------
with tab_detail:
    col_tbl, col_ins = st.columns([0.62, 0.38])

    with col_tbl:
        st.subheader("Tabel Hasil Analisis: 10 Karyawan dengan Gaji Tertinggi")

        f_top1, f_top2 = st.columns(2)
        avail_depts_top = ["Semua Departemen"] + sorted(
            df_emp_active["dept_name"].dropna().unique().tolist()
        )
        with f_top1:
            sel_dept_top = st.selectbox(
                "Filter Departemen (Department):",
                options=avail_depts_top,
                index=0,
                key="filter_dept_top_emp",
            )

        df_top_base = df_emp_active.copy()
        if sel_dept_top != "Semua Departemen":
            df_top_base = df_top_base[df_top_base["dept_name"] == sel_dept_top]

        avail_titles_top = ["Semua Jabatan"] + sorted(
            df_top_base["title"].dropna().unique().tolist()
        )
        with f_top2:
            sel_title_top = st.selectbox(
                "Filter Jabatan (Job Title):",
                options=avail_titles_top,
                index=0,
                key="filter_title_top_emp",
            )

        if sel_title_top != "Semua Jabatan":
            df_top_base = df_top_base[df_top_base["title"] == sel_title_top]

        top_earners_tbl = (
            df_top_base[["emp_no", "nama_karyawan", "dept_name", "title", "gender", "salary"]]
            .sort_values("salary", ascending=False)
            .head(10)
        )

        if top_earners_tbl.empty:
            st.info("Tidak ada data karyawan pada departemen/jabatan yang dipilih.")
        else:
            tbl_disp = top_earners_tbl.reset_index(drop=True)
            tbl_disp.index = tbl_disp.index + 1
            tbl_disp.index.name = "No"
            tbl_disp_fmt = tbl_disp.rename(
                columns={
                    "emp_no": "ID Karyawan",
                    "nama_karyawan": "Nama Lengkap",
                    "dept_name": "Departemen",
                    "title": "Jabatan",
                    "gender": "Gender",
                    "salary": "Gaji Tahunan (USD)",
                }
            )
            st.dataframe(
                tbl_disp_fmt.style.format({"Gaji Tahunan (USD)": "${:,.2f}"}),
                use_container_width=True,
            )

    with col_ins:
        st.subheader("Insight Utama")

        top_dept_row = df_dept.iloc[0]
        top_dept_pct = (
            (top_dept_row["jumlah_karyawan"] / active_emp) * 100
            if active_emp > 0
            else 0.0
        )
        if len(df_dept) > 1:
            low_dept_row = df_dept.iloc[-1]
            low_dept_pct = (
                (low_dept_row["jumlah_karyawan"] / active_emp) * 100
                if active_emp > 0
                else 0.0
            )
            teks_ins_dept = (
                f"**1. Dominasi departemen.** **{top_dept_row['dept_name']}** memiliki karyawan aktif "
                f"terbanyak, yaitu **{top_dept_row['jumlah_karyawan']:,} orang** atau **{top_dept_pct:.1f}%** dari total "
                f"(terkecil: **{low_dept_row['dept_name']}** sebanyak **{low_dept_row['jumlah_karyawan']:,} orang** atau {low_dept_pct:.1f}%)."
            )
        else:
            teks_ins_dept = (
                f"**1. Fokus departemen aktif.** Filter saat ini menampilkan departemen tunggal "
                f"**{top_dept_row['dept_name']}** dengan **{top_dept_row['jumlah_karyawan']:,} karyawan** "
                f"(rata-rata gaji **${top_dept_row['rata_rata_gaji']:,.2f}**)."
            )
        st.info(teks_ins_dept)

        peak_yr = df_hire_yoy.loc[df_hire_yoy["jumlah_rekrutmen"].idxmax()]
        low_yr = df_hire_yoy.loc[df_hire_yoy["jumlah_rekrutmen"].idxmin()]
        if len(df_hire_yoy) > 1:
            first_v = df_hire_yoy.iloc[0]["jumlah_rekrutmen"]
            last_v = df_hire_yoy.iloc[-1]["jumlah_rekrutmen"]
            pct_chg = ((last_v - first_v) / first_v * 100) if first_v > 0 else 0.0
            arah = "naik" if pct_chg >= 0 else "turun"
            teks_ins_tren = (
                f"**2. Tren rekrutmen.** Tahun dengan rekrutmen aktif tertinggi adalah **{int(peak_yr['hire_year'])}** "
                f"(**{int(peak_yr['jumlah_rekrutmen']):,} orang**) dan terendah pada **{int(low_yr['hire_year'])}** "
                f"({int(low_yr['jumlah_rekrutmen']):,} orang). Dari {int(df_hire_yoy.iloc[0]['hire_year'])} ke "
                f"{int(df_hire_yoy.iloc[-1]['hire_year'])} **{arah} {abs(pct_chg):.1f}%**."
            )
        else:
            teks_ins_tren = (
                f"**2. Tren rekrutmen.** Tahun aktif **{int(peak_yr['hire_year'])}** mencatat "
                f"**{int(peak_yr['jumlah_rekrutmen']):,} karyawan**."
            )
        st.info(teks_ins_tren)

        df_title_sorted_sal = df_title.sort_values("gaji_rata_rata", ascending=False)
        top_t = df_title_sorted_sal.iloc[0]
        skew_text = (
            "condong ke atas (positively skewed)"
            if avg_salary > median_salary
            else "relatif simetris"
        )
        st.info(
            f"**3. Struktur kompensasi.** Jabatan **{top_t['title']}** mencatat rata-rata gaji tertinggi "
            f"(**${top_t['gaji_rata_rata']:,.2f}**). Perbandingan Mean (**${avg_salary:,.2f}**) vs "
            f"Median (**${median_salary:,.2f}**) menunjukkan distribusi gaji {skew_text}."
        )

    st.divider()

    # Dual-Axis Chart Departemen (Batang Kuning Emas + Garis Cokelat Tua)
    st.subheader("Perbandingan Jumlah Karyawan dan Rata-rata Gaji per Departemen (Dual-Axis)")
    fig_dual = go.Figure()
    fig_dual.add_trace(
        go.Bar(
            x=df_dept["dept_name"],
            y=df_dept["jumlah_karyawan"],
            name="Jumlah Karyawan Aktif",
            marker_color="#F59E0B",
        )
    )
    fig_dual.add_trace(
        go.Scatter(
            x=df_dept["dept_name"],
            y=df_dept["rata_rata_gaji"],
            mode="lines+markers",
            name="Rata-rata Gaji ($)",
            line=dict(color="#78350F", width=3),
            marker=dict(color="#92400E", size=7),
            yaxis="y2",
        )
    )
    fig_dual.update_layout(
        xaxis=dict(title="Departemen"),
        yaxis=dict(title="Jumlah Karyawan Aktif", showgrid=False),
        yaxis2=dict(
            title="Rata-rata Gaji ($)", overlaying="y", side="right", showgrid=False
        ),
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFDF5",
        font=dict(color="#1F2937"),
        legend=dict(x=1, y=1.12),
        height=420,
    )
    st.plotly_chart(fig_dual, use_container_width=True)

    st.divider()

    # Box Plot Sebaran Gaji per Jabatan
    st.subheader("Analisis Sebaran & Kuartil Gaji per Jabatan (Box Plot)")
    df_box_sample = (
        df_emp_active.sample(n=50000, random_state=42)
        if len(df_emp_active) > 50000
        else df_emp_active
    )
    fig_box = px.box(
        df_box_sample,
        x="title",
        y="salary",
        color="title",
        color_discrete_sequence=YELLOW_PALETTE,
        labels={"title": "Jabatan (Title)", "salary": "Gaji Tahunan ($)"},
        template="plotly_white",
        height=420,
    )
    fig_box.update_layout(
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFDF5",
        font=dict(color="#1F2937"),
    )
    st.plotly_chart(fig_box, use_container_width=True)

    st.divider()

    # Treemap Hierarki SDM (Gradasi Kuning-Oranye-Cokelat)
    st.subheader("Hierarki Beban Anggaran Gaji Berdasarkan Department, Title, dan Gender (Treemap)")
    treemap_emp = df_treemap_raw.copy()
    treemap_emp["Anggaran (Terformat)"] = treemap_emp["total_gaji"].apply(
        lambda v: "${:,.2f} M".format(v / 1_000_000) if v >= 0 else "$0.00 M"
    )
    fig_tree = px.treemap(
        treemap_emp,
        path=["dept_name", "title", "gender_label"],
        values="total_gaji",
        hover_name="Anggaran (Terformat)",
        hover_data=["jumlah_karyawan", "Anggaran (Terformat)"],
        color="total_gaji",
        color_continuous_scale="YlOrBr",
        height=550,
    )
    fig_tree.update_traces(textinfo="label+value")
    fig_tree.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#1F2937"),
    )
    st.plotly_chart(fig_tree, use_container_width=True)

    st.divider()

    # Profil Manajer Departemen (dept_manager) & Peringkat Top 3 per Departemen (DENSE_RANK)
    col_mgr, col_rnk = st.columns(2)
    with col_mgr:
        st.subheader("Riwayat & Profil Manajer Departemen (`dept_manager`)")
        st.dataframe(
            df_managers.style.format(
                {
                    "lama_menjabat_tahun": "{:,} Thn",
                    "gaji_terakhir": lambda v: f"${v:,.2f}" if pd.notnull(v) else "N/A",
                }
            ),
            use_container_width=True,
            height=350,
        )
    with col_rnk:
        st.subheader("Top 3 Gaji Tertinggi per Departemen (`DENSE_RANK`)")
        st.dataframe(
            df_rank_dept.style.format({"salary": "${:,.2f}"}),
            use_container_width=True,
            height=350,
        )

    st.divider()

    # Audit Data & Unduh CSV dengan Filter Khusus
    sub_audit, sub_kpi = st.tabs(
        ["📥 Audit Data & Unduh CSV", "📖 Definisi KPI & Aturan Grain"]
    )
    with sub_audit:
        col_t1, col_t2 = st.columns(2)

        with col_t1:
            st.write("**Ringkasan Beban Gaji & Statistik per Departemen (`HAVING`)**")
            sel_audit_dept = st.multiselect(
                "Filter Departemen:",
                options=sorted(df_having_budget["dept_name"].unique().tolist()),
                default=sorted(df_having_budget["dept_name"].unique().tolist()),
                key="audit_dept_filter",
            )
            df_audit_dept = df_having_budget[
                df_having_budget["dept_name"].isin(sel_audit_dept)
            ]
            st.dataframe(
                df_audit_dept.style.format(
                    {
                        "jumlah_karyawan": "{:,}",
                        "total_beban_gaji": "${:,.2f}",
                        "rata_rata_gaji": "${:,.2f}",
                        "gaji_terendah": "${:,.2f}",
                        "gaji_tertinggi": "${:,.2f}",
                    }
                ),
                use_container_width=True,
            )
            st.download_button(
                "Unduh CSV Ringkasan Departemen (Sesuai Filter)",
                data=df_audit_dept.to_csv(index=False).encode("utf-8"),
                file_name="Employees_Ringkasan_Departemen.csv",
                mime="text/csv",
                key="btn_dl_emp_dept",
            )

        with col_t2:
            st.write("**Profil & Masa Jabatan Manajer Departemen**")
            sel_audit_status_mgr = st.multiselect(
                "Filter Status Manajer:",
                options=sorted(df_managers["status_jabatan"].unique().tolist()),
                default=sorted(df_managers["status_jabatan"].unique().tolist()),
                key="audit_mgr_status_filter",
            )
            df_audit_mgr = df_managers[
                df_managers["status_jabatan"].isin(sel_audit_status_mgr)
            ]
            st.dataframe(df_audit_mgr, use_container_width=True)
            st.download_button(
                "Unduh CSV Profil Manajer (Sesuai Filter)",
                data=df_audit_mgr.to_csv(index=False).encode("utf-8"),
                file_name="Employees_Profil_Manajer.csv",
                mime="text/csv",
                key="btn_dl_emp_mgr",
            )

    with sub_kpi:
        st.markdown(
            f"""
            ### Kamus Definisi Metrik & Aturan Grain Basis Data Employees
1. **Aturan Grain Status Aktif (`to_date = '9999-01-01'`):** Tabel `dept_emp`, `titles`, dan `salaries` menyimpan seluruh riwayat historis promosi dan kenaikan gaji. Filter wajib `to_date = '9999-01-01'` diterapkan pada ketiga tabel tersebut agar setiap karyawan hanya dihitung 1 kali sesuai status aktif terakhirnya (bebas *fan-out / double counting*).
2. **Total Karyawan Aktif:** `COUNT(DISTINCT emp_no)` pada filter aktif, dilengkapi indikator rasio retensi terhadap total karyawan historis (`{total_historical_emp:,}` orang).
3. **Total Anggaran Gaji Tahunan:** `SUM(salary)` seluruh karyawan aktif terpilih, beserta rata-rata beban anggaran per departemen.
4. **Rata-rata Gaji & Median Gaji:** `AVG(salary)` dan nilai tengah (`MEDIAN`) gaji aktif tahunan untuk mengukur pemusatan dan kemiringan (*skewness*) distribusi kompensasi.
5. **Rentang Gaji (Min – Max):** `MIN(salary)` hingga `MAX(salary)` beserta selisih *Salary Spread*.
6. **Rata-rata Masa Kerja & Rata-rata Usia:** Dihitung menggunakan `TIMESTAMPDIFF(YEAR, hire_date/birth_date, '{cutoff_date_str}')` berdasarkan tanggal *cut-off* terakhir database (`MAX(from_date)` pada tabel `salaries`).
            """
        )
