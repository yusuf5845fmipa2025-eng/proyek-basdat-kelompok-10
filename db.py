import pandas as pd
import streamlit as st
from sqlalchemy import bindparam, create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import SQLAlchemyError

# Nama section di .streamlit/secrets.toml
DB_CM = "mysql_classicmodels"
DB_EMP = "mysql_employees"


@st.cache_resource
def get_engine(db_key: str = DB_CM):
    """Membuat dan menyimpan SQLAlchemy Engine di cache resource."""
    try:
        cfg = st.secrets[db_key]
        url = URL.create(
            drivername="mysql+pymysql",
            username=cfg["username"],
            password=cfg["password"],
            host=cfg["host"],
            port=int(cfg["port"]),
            database=cfg["database"],
        )
        return create_engine(url, pool_pre_ping=True, pool_recycle=3600)
    except (KeyError, FileNotFoundError) as e:
        st.error(f"Konfigurasi '{db_key}' tidak ditemukan di .streamlit/secrets.toml: {e}")
        st.stop()


@st.cache_data(ttl=600, show_spinner=False)
def run_query(sql: str, db_key: str = DB_CM, params: dict | None = None) -> pd.DataFrame:
    """Menjalankan query SELECT dan mengembalikan DataFrame.

    - params berisi nilai untuk parameter :nama di dalam SQL.
    - Jika nilai param berupa list, otomatis dipakai untuk klausa IN :nama.
    - Param yang tidak muncul di SQL diabaikan.
    """
    params = params or {}
    used = {k: v for k, v in params.items() if f":{k}" in sql}

    stmt = text(sql)
    list_params = [
        bindparam(k, expanding=True)
        for k, v in used.items()
        if isinstance(v, (list, tuple))
    ]
    if list_params:
        stmt = stmt.bindparams(*list_params)

    engine = get_engine(db_key)
    try:
        with engine.connect() as conn:
            return pd.read_sql_query(stmt, con=conn, params=used)
    except SQLAlchemyError as e:
        st.error(f"Gagal membaca data dari '{db_key}'.\n\nDetail teknis: {e}")
        st.stop()