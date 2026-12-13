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
    page_title="Analitik Penjualan ClassicModels",
    page_icon="🏎️",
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
        /* Label KPI (Total Penjualan, Profit Bersih, dll.) */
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
# 2. PENGAMBILAN DATA RELASIONAL MYSQL (GRAIN: ITEM PESANAN & PEMBAYARAN)
# ==============================================================================
def load_classicmodels_data():
    sql_orders = """
    SELECT
        od.orderNumber,
        od.productCode,
        od.quantityOrdered,
        od.priceEach,
        (od.quantityOrdered * od.priceEach) AS total_sales,
        (od.quantityOrdered * (od.priceEach - p.buyPrice)) AS gross_profit,
        o.orderDate,
        o.requiredDate,
        o.shippedDate,
        DATEDIFF(o.shippedDate, o.orderDate) AS shipping_days,
        o.status,
        c.customerNumber,
        c.customerName,
        c.city,
        c.country,
        COALESCE(CONCAT(e.firstName, ' ', e.lastName), 'Tanpa Sales Rep') AS sales_rep,
        COALESCE(off.territory, 'Unassigned') AS territory,
        p.productName,
        p.productLine,
        p.productScale
    FROM orderdetails od
    JOIN orders o ON od.orderNumber = o.orderNumber
    LEFT JOIN customers c ON o.customerNumber = c.customerNumber
    LEFT JOIN employees e ON c.salesRepEmployeeNumber = e.employeeNumber
    LEFT JOIN offices off ON e.officeCode = off.officeCode
    LEFT JOIN products p ON od.productCode = p.productCode
    """

    sql_payments = """
    SELECT
        pay.customerNumber,
        pay.checkNumber,
        pay.paymentDate,
        pay.amount,
        c.country,
        COALESCE(off.territory, 'Unassigned') AS territory
    FROM payments pay
    LEFT JOIN customers c ON pay.customerNumber = c.customerNumber
    LEFT JOIN employees e ON c.salesRepEmployeeNumber = e.employeeNumber
    LEFT JOIN offices off ON e.officeCode = off.officeCode
    """

    df_ord = run_query(sql_orders, db_key="mysql_classicmodels")
    df_pay = run_query(sql_payments, db_key="mysql_classicmodels")

    df_ord["orderDate"] = pd.to_datetime(df_ord["orderDate"])
    df_ord["requiredDate"] = pd.to_datetime(df_ord["requiredDate"])
    df_ord["shippedDate"] = pd.to_datetime(df_ord["shippedDate"])
    df_ord["Month_Year"] = df_ord["orderDate"].dt.strftime("%Y-%m")
    df_pay["paymentDate"] = pd.to_datetime(df_pay["paymentDate"])

    return df_ord, df_pay


df_orders, df_payments = load_classicmodels_data()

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
        "🏎️ Dashboard Analitik Penjualan Interaktif ClassicModels</h1>",
        unsafe_allow_html=True,
    )
st.divider()

# ==============================================================================
# 4. SIDEBAR FILTER GLOBAL
# ==============================================================================
st.sidebar.header("🎛️ Filter ClassicModels")
min_date = df_orders["orderDate"].min().date()
max_date = df_orders["orderDate"].max().date()

date_range = st.sidebar.date_input(
    "Rentang Tanggal Transaksi:",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = end_date = (
        date_range[0] if isinstance(date_range, tuple) else date_range
    )

all_status = sorted(df_orders["status"].dropna().unique().tolist())
selected_status = st.sidebar.multiselect(
    "Status Pesanan:", options=all_status, default=all_status
)

all_lines = sorted(df_orders["productLine"].dropna().unique().tolist())
selected_lines = st.sidebar.multiselect(
    "Kategori (Product Line):", options=all_lines, default=all_lines
)

all_countries = sorted(df_orders["country"].dropna().unique().tolist())
selected_countries = st.sidebar.multiselect(
    "Negara Pelanggan (Country):", options=all_countries, default=all_countries
)

st.sidebar.divider()
if st.sidebar.button("🔄 Muat Ulang Data (Hapus Cache)", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

# ==============================================================================
# 5. LOGIKA FILTER & SINKRONISASI DATA KPI (PRIORITAS UTAMA)
# ==============================================================================
mask_ord = (
    (df_orders["orderDate"].dt.date >= start_date)
    & (df_orders["orderDate"].dt.date <= end_date)
    & (df_orders["status"].isin(selected_status))
    & (df_orders["productLine"].isin(selected_lines))
    & (df_orders["country"].isin(selected_countries))
)
df_ord_filt = df_orders.loc[mask_ord].copy()

active_cust_ids = df_ord_filt["customerNumber"].unique()
is_line_filtered = len(selected_lines) < df_orders["productLine"].nunique()

mask_pay = (
    (df_payments["paymentDate"].dt.date >= start_date)
    & (df_payments["paymentDate"].dt.date <= end_date)
    & (df_payments["country"].isin(selected_countries))
)
if is_line_filtered:
    mask_pay = mask_pay & (df_payments["customerNumber"].isin(active_cust_ids))

df_pay_filt = df_payments.loc[mask_pay].copy()

# ==============================================================================
# 6. PERHITUNGAN & TAMPILAN 6 KARTU KPI (GRID 2 BARIS × 3 KOLOM AGAR UTUH)
# ==============================================================================
st.caption(
    f"📅 Periode Aktif: **{start_date}** s.d. **{end_date}** | "
    "Catatan: Metrik penjualan & profit dihitung berdasarkan `orderDate`, waktu kirim hanya menghitung pesanan dengan `shippedDate`, "
    "dan kas masuk berdasarkan `paymentDate`."
)

if df_ord_filt.empty:
    total_penjualan = 0.0
    profit_bersih = 0.0
    margin_pct = 0.0
    jumlah_pesanan = 0
    rata_rata_pesanan = 0.0
    total_pelanggan = 0
    rata_rata_kirim = 0.0
    pct_tepat_waktu = 0.0
    kas_diterima = 0.0
else:
    total_penjualan = float(df_ord_filt["total_sales"].sum())
    profit_bersih = float(df_ord_filt["gross_profit"].sum())
    margin_pct = (profit_bersih / total_penjualan * 100) if total_penjualan > 0 else 0.0
    jumlah_pesanan = int(df_ord_filt["orderNumber"].nunique())
    rata_rata_pesanan = (
        total_penjualan / jumlah_pesanan if jumlah_pesanan > 0 else 0.0
    )
    total_pelanggan = int(df_ord_filt["customerNumber"].nunique())
    kas_diterima = float(df_pay_filt["amount"].sum()) if not df_pay_filt.empty else 0.0

    df_shipped_orders = df_ord_filt.dropna(subset=["shipping_days"]).drop_duplicates(
        subset=["orderNumber"]
    )
    if not df_shipped_orders.empty:
        rata_rata_kirim = float(df_shipped_orders["shipping_days"].mean())
        tepat_waktu = (
            df_shipped_orders["shippedDate"] <= df_shipped_orders["requiredDate"]
        ).sum()
        pct_tepat_waktu = tepat_waktu / len(df_shipped_orders) * 100
    else:
        rata_rata_kirim = 0.0
        pct_tepat_waktu = 0.0

row1_k1, row1_k2, row1_k3 = st.columns(3)
row1_k1.metric(
    "💰 Total Penjualan",
    f"${total_penjualan:,.2f}",
    delta="Pendapatan kotor terfilter",
    delta_color="off",
)
row1_k2.metric(
    "💵 Profit Bersih (Gross Profit)",
    f"${profit_bersih:,.2f}",
    delta=f"Margin keuntungan: {margin_pct:.1f}%",
    delta_color="off",
)
row1_k3.metric(
    "📦 Jumlah Pesanan",
    f"{jumlah_pesanan:,}",
    delta="Pesanan unik (bebas duplikasi item)",
    delta_color="off",
)

row2_k1, row2_k2, row2_k3 = st.columns(3)
row2_k1.metric(
    "🧾 Rata-rata Nilai Pesanan",
    f"${rata_rata_pesanan:,.2f}",
    delta="Rata-rata per pesanan unik",
    delta_color="off",
)
row2_k2.metric(
    "👥 Total Pelanggan (Unik)",
    f"{total_pelanggan:,}",
    delta=f"Kas masuk: ${kas_diterima:,.2f}" + (" (terkait)" if is_line_filtered else ""),
    delta_color="off",
)
row2_k3.metric(
    "🚚 Rata-rata Waktu Kirim",
    f"{rata_rata_kirim:.2f} Hari",
    delta=f"{pct_tepat_waktu:.0f}% dikirim tepat waktu",
    delta_color="off",
)

st.divider()

if df_ord_filt.empty:
    st.warning("⚠️ Tidak ditemukan data pesanan pada kombinasi filter yang dipilih.")
    st.stop()

# ==============================================================================
# 7. AGREGASI DATA UTAMA UNTUK VISUALISASI & INSIGHT
# ==============================================================================
sales_over_time = (
    df_ord_filt.groupby("Month_Year", as_index=False)[["total_sales", "gross_profit"]]
    .sum()
    .sort_values("Month_Year")
)

sales_by_line = (
    df_ord_filt.groupby("productLine", as_index=False)[["total_sales", "gross_profit"]]
    .sum()
    .sort_values("total_sales", ascending=False)
)

country_perf = (
    df_ord_filt.groupby("country", as_index=False)[
        ["total_sales", "gross_profit", "quantityOrdered"]
    ]
    .sum()
    .sort_values("total_sales", ascending=False)
)

treemap_df = (
    df_ord_filt.groupby(["territory", "country", "city"], as_index=False)["total_sales"]
    .sum()
)
treemap_df["Penjualan (Terformat)"] = treemap_df["total_sales"].apply(
    lambda v: "${:,.2f} K".format(v / 1000) if v >= 0 else "$0.00 K"
)

# ==============================================================================
# 8. NAVIGASI TABS: RINGKASAN UTAMA VS ANALITIK DETAIL (GULIR)
# ==============================================================================
tab_exec, tab_detail = st.tabs(
    ["📊 Ringkasan Eksekutif", "🔍 Analitik Detail, Wilayah & Audit SQL"]
)

# ------------------------------------------------------------------------------
# TAB 1: RINGKASAN EKSEKUTIF (NUANSA KUNING / EMAS)
# ------------------------------------------------------------------------------
with tab_exec:
    r1_c1, r1_c2, r1_c3 = st.columns([0.34, 0.36, 0.30])

    with r1_c1:
        fig_bar_line = px.bar(
            sales_by_line,
            x="productLine",
            y="total_sales",
            labels={"productLine": "Product Line", "total_sales": "Penjualan (USD)"},
            title="Pendapatan per Lini Produk",
            color_discrete_sequence=["#D97706"],
            template="plotly_white",
            height=330,
        )
        fig_bar_line.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#FFFDF5",
            font=dict(color="#1F2937"),
            margin=dict(l=10, r=10, t=40, b=10),
        )
        st.plotly_chart(fig_bar_line, use_container_width=True)

    with r1_c2:
        fig_line = px.line(
            sales_over_time,
            x="Month_Year",
            y="total_sales",
            markers=True,
            labels={"Month_Year": "Bulan-Tahun", "total_sales": "Penjualan (USD)"},
            title="Tren Penjualan per Bulan",
            color_discrete_sequence=["#B45309"],
            template="plotly_white",
            height=330,
        )
        fig_line.update_traces(
            line=dict(width=3, color="#B45309"),
            marker=dict(size=7, color="#F59E0B", line=dict(width=1.5, color="#78350F")),
        )
        fig_line.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#FFFDF5",
            font=dict(color="#1F2937"),
            margin=dict(l=10, r=10, t=40, b=10),
        )
        st.plotly_chart(fig_line, use_container_width=True)

    with r1_c3:
        top10_country = country_perf.head(10).sort_values("total_sales", ascending=True)
        fig_country = px.bar(
            top10_country,
            x="total_sales",
            y="country",
            orientation="h",
            color="country",
            color_discrete_sequence=YELLOW_PALETTE,
            labels={"country": "", "total_sales": "Penjualan (USD)"},
            title="10 Negara dengan Penjualan Tertinggi",
            template="plotly_white",
            height=330,
        )
        fig_country.update_layout(
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#FFFDF5",
            font=dict(color="#1F2937"),
            margin=dict(l=10, r=10, t=40, b=10),
        )
        st.plotly_chart(fig_country, use_container_width=True)

# ------------------------------------------------------------------------------
# TAB 2: ANALITIK DETAIL, FILTER WILAYAH PRODUK, INSIGHT & AUDIT DATA
# ------------------------------------------------------------------------------
with tab_detail:
    col_tbl, col_ins = st.columns([0.62, 0.38])

    with col_tbl:
        st.subheader("Tabel Hasil Analisis: 10 Produk dengan Penjualan Tertinggi")

        f_top1, f_top2 = st.columns(2)
        avail_territories = ["Semua Wilayah"] + sorted(
            df_ord_filt["territory"].dropna().unique().tolist()
        )
        with f_top1:
            sel_terr_top = st.selectbox(
                "Filter Wilayah (Territory):",
                options=avail_territories,
                index=0,
                key="filter_terr_top_prod",
            )

        df_top_base = df_ord_filt.copy()
        if sel_terr_top != "Semua Wilayah":
            df_top_base = df_top_base[df_top_base["territory"] == sel_terr_top]

        avail_countries_top = ["Semua Negara"] + sorted(
            df_top_base["country"].dropna().unique().tolist()
        )
        with f_top2:
            sel_country_top = st.selectbox(
                "Filter Negara (Country):",
                options=avail_countries_top,
                index=0,
                key="filter_country_top_prod",
            )

        if sel_country_top != "Semua Negara":
            df_top_base = df_top_base[df_top_base["country"] == sel_country_top]

        top_products_wilayah = (
            df_top_base.groupby(["productName", "productLine"], as_index=False)
            .agg(
                total_penjualan=("total_sales", "sum"),
                profit_bersih=("gross_profit", "sum"),
                unit_terjual=("quantityOrdered", "sum"),
            )
            .sort_values("total_penjualan", ascending=False)
            .head(10)
        )

        if top_products_wilayah.empty:
            st.info("Tidak ada data penjualan produk pada wilayah/negara yang dipilih.")
        else:
            tbl_disp = top_products_wilayah.reset_index(drop=True)
            tbl_disp.index = tbl_disp.index + 1
            tbl_disp.index.name = "No"
            tbl_disp_fmt = tbl_disp.rename(
                columns={
                    "productName": "Nama Produk",
                    "productLine": "Lini Produk",
                    "unit_terjual": "Jumlah Terjual",
                    "total_penjualan": "Penjualan (USD)",
                    "profit_bersih": "Profit Bersih (USD)",
                }
            )
            st.dataframe(
                tbl_disp_fmt.style.format(
                    {
                        "Penjualan (USD)": "${:,.2f}",
                        "Profit Bersih (USD)": "${:,.2f}",
                        "Jumlah Terjual": "{:,}",
                    }
                ),
                use_container_width=True,
            )

    with col_ins:
        st.subheader("Insight Utama")

        top_line_row = sales_by_line.iloc[0]
        top_line_pct = (
            (top_line_row["total_sales"] / total_penjualan) * 100
            if total_penjualan > 0
            else 0.0
        )
        if len(sales_by_line) > 1:
            low_line_row = sales_by_line.iloc[-1]
            low_line_pct = (
                (low_line_row["total_sales"] / total_penjualan) * 100
                if total_penjualan > 0
                else 0.0
            )
            teks_ins_line = (
                f"**1. Dominasi lini produk.** **{top_line_row['productLine']}** adalah lini dengan penjualan "
                f"tertinggi, yaitu **${top_line_row['total_sales']:,.2f}** atau **{top_line_pct:.1f}%** dari total "
                f"(terendah: **{low_line_row['productLine']}** sebesar **${low_line_row['total_sales']:,.2f}** atau {low_line_pct:.1f}%)."
            )
        else:
            teks_ins_line = (
                f"**1. Fokus lini produk aktif.** Filter saat ini menampilkan kategori tunggal "
                f"**{top_line_row['productLine']}** dengan penjualan sebesar "
                f"**${top_line_row['total_sales']:,.2f}** (profit bersih **${top_line_row['gross_profit']:,.2f}**)."
            )
        st.info(teks_ins_line)

        peak_m = sales_over_time.loc[sales_over_time["total_sales"].idxmax()]
        low_m = sales_over_time.loc[sales_over_time["total_sales"].idxmin()]
        if len(sales_over_time) > 1:
            first_v = sales_over_time.iloc[0]["total_sales"]
            last_v = sales_over_time.iloc[-1]["total_sales"]
            pct_chg = ((last_v - first_v) / first_v * 100) if first_v > 0 else 0.0
            arah = "naik" if pct_chg >= 0 else "turun"
            teks_ins_tren = (
                f"**2. Tren penjualan.** Bulan dengan penjualan tertinggi adalah **{peak_m['Month_Year']}** "
                f"(**${peak_m['total_sales']:,.2f}**) dan terendah pada **{low_m['Month_Year']}** "
                f"(${low_m['total_sales']:,.2f}). Dari {sales_over_time.iloc[0]['Month_Year']} ke "
                f"{sales_over_time.iloc[-1]['Month_Year']} **{arah} {abs(pct_chg):.1f}%**."
            )
        else:
            teks_ins_tren = (
                f"**2. Tren penjualan.** Bulan aktif **{peak_m['Month_Year']}** mencatat penjualan "
                f"**${peak_m['total_sales']:,.2f}**."
            )
        st.info(teks_ins_tren)

        top_c = country_perf.iloc[0]
        top_c_pct = (
            (top_c["total_sales"] / total_penjualan) * 100
            if total_penjualan > 0
            else 0.0
        )
        top3_names = ", ".join(country_perf.head(3)["country"].tolist())
        top3_pct = (
            (country_perf.head(3)["total_sales"].sum() / total_penjualan) * 100
            if total_penjualan > 0
            else 0.0
        )
        st.info(
            f"**3. Konsentrasi negara.** **{top_c['country']}** menyumbang **{top_c_pct:.1f}%** penjualan "
            f"(${top_c['total_sales']:,.2f}). Negara teratas ({top3_names}) mencakup **{top3_pct:.1f}%**."
        )

    st.divider()

    # Dual-Axis Chart Country (Batang Kuning Emas + Garis Cokelat Tua)
    st.subheader("Perbandingan Penjualan ($) dan Unit Terjual per Country (Dual-Axis)")
    fig_dual = go.Figure()
    fig_dual.add_trace(
        go.Bar(
            x=country_perf["country"],
            y=country_perf["total_sales"],
            name="Total Penjualan ($)",
            marker_color="#F59E0B",
        )
    )
    fig_dual.add_trace(
        go.Scatter(
            x=country_perf["country"],
            y=country_perf["quantityOrdered"],
            mode="lines+markers",
            name="Unit Terjual",
            line=dict(color="#78350F", width=3),
            marker=dict(color="#92400E", size=7),
            yaxis="y2",
        )
    )
    fig_dual.update_layout(
        xaxis=dict(title="Country"),
        yaxis=dict(title="Total Penjualan ($)", showgrid=False),
        yaxis2=dict(
            title="Unit Terjual", overlaying="y", side="right", showgrid=False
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

    # Treemap Hierarki Wilayah (Gradasi Kuning-Oranye-Cokelat)
    st.subheader("Hierarki Total Penjualan Berdasarkan Territory, Country, dan City (Treemap)")
    fig_tree = px.treemap(
        treemap_df,
        path=["territory", "country", "city"],
        values="total_sales",
        hover_name="Penjualan (Terformat)",
        hover_data=["Penjualan (Terformat)"],
        color="total_sales",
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

    # Audit Data & Unduh CSV dengan Filter Khusus
    sub_audit, sub_kpi = st.tabs(
        ["📥 Audit Data & Unduh CSV", "📖 Definisi KPI & Aturan Grain"]
    )
    with sub_audit:
        col_t1, col_t2 = st.columns(2)

        with col_t1:
            st.write("**Ringkasan Penjualan per Territory & City**")
            fa1, fa2 = st.columns(2)
            with fa1:
                audit_terr_opts = sorted(
                    treemap_df["territory"].dropna().unique().tolist()
                )
                sel_audit_terr = st.multiselect(
                    "Filter Territory:",
                    options=audit_terr_opts,
                    default=audit_terr_opts,
                    key="audit_terr_filter",
                )
            with fa2:
                audit_country_opts = sorted(
                    treemap_df[treemap_df["territory"].isin(sel_audit_terr)]["country"]
                    .dropna()
                    .unique()
                    .tolist()
                )
                sel_audit_country = st.multiselect(
                    "Filter Country:",
                    options=audit_country_opts,
                    default=audit_country_opts,
                    key="audit_country_filter",
                )

            df_audit_wilayah = treemap_df[
                (treemap_df["territory"].isin(sel_audit_terr))
                & (treemap_df["country"].isin(sel_audit_country))
            ].drop(columns=["Penjualan (Terformat)"])

            st.dataframe(df_audit_wilayah, use_container_width=True)
            st.download_button(
                "Unduh CSV Territory & City (Sesuai Filter)",
                data=df_audit_wilayah.to_csv(index=False).encode("utf-8"),
                file_name="Penjualan_Territory_City_Terfilter.csv",
                mime="text/csv",
                key="btn_dl_wilayah",
            )

        with col_t2:
            st.write("**Data Pesanan Terfilter (Raw Data)**")
            fb1, fb2 = st.columns(2)
            with fb1:
                audit_line_opts = sorted(
                    df_ord_filt["productLine"].dropna().unique().tolist()
                )
                sel_audit_line = st.multiselect(
                    "Filter Lini Produk:",
                    options=audit_line_opts,
                    default=audit_line_opts,
                    key="audit_line_filter",
                )
            with fb2:
                audit_terr_raw_opts = sorted(
                    df_ord_filt["territory"].dropna().unique().tolist()
                )
                sel_audit_terr_raw = st.multiselect(
                    "Filter Territory Pesanan:",
                    options=audit_terr_raw_opts,
                    default=audit_terr_raw_opts,
                    key="audit_terr_raw_filter",
                )

            df_audit_orders = df_ord_filt[
                (df_ord_filt["productLine"].isin(sel_audit_line))
                & (df_ord_filt["territory"].isin(sel_audit_terr_raw))
            ].copy()

            st.dataframe(df_audit_orders, use_container_width=True)
            st.download_button(
                "Unduh CSV Pesanan Terfilter (Sesuai Filter)",
                data=df_audit_orders.to_csv(index=False).encode("utf-8"),
                file_name="ClassicModels_Pesanan_Terfilter.csv",
                mime="text/csv",
                key="btn_dl_orders",
            )

    with sub_kpi:
        st.markdown(
            """
            ### Kamus Definisi Metrik & Aturan Grain Basis Data ClassicModels
1. **Total Penjualan:** `SUM(quantityOrdered * priceEach)` dari tabel `orderdetails` berdasarkan `orderDate`.
2. **Profit Bersih (Gross Profit):** `SUM(quantityOrdered * (priceEach - buyPrice))` menggunakan harga modal katalog (`buyPrice`) pada tabel `products`, beserta rasio margin keuntungannya.
3. **Jumlah Pesanan:** `COUNT(DISTINCT orderNumber)` — mencegah penggandaan (*fan-out*) akibat satu nomor pesanan memiliki banyak baris item produk.
4. **Rata-rata Nilai Pesanan:** `Total Penjualan / Jumlah Pesanan`, mengukur rata-rata nilai transaksi per pesanan unik.
5. **Total Pelanggan (Unik):** `COUNT(DISTINCT customerNumber)` yang melakukan pemesanan pada filter aktif, dilengkapi indikator **Kas Diterima** (`SUM(amount)` dari `payments`) yang diselaraskan dengan pelanggan terkait.
6. **Rata-rata Waktu Kirim:** `AVG(DATEDIFF(shippedDate, orderDate))` dalam satuan hari, dihitung hanya pada pesanan unik yang telah memiliki `shippedDate`, beserta persentase ketepatan waktu (`shippedDate <= requiredDate`).
            """
        )
