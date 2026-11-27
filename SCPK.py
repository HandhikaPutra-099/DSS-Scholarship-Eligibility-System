"""SPK Beasiswa — single-file edition.

UI/UX tetap menggunakan desain Streamlit asli. Seluruh fungsi fuzzy dari
spk_core.py digabungkan ke file ini agar tidak membutuhkan modul terpisah.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
import zipfile
from itertools import product, product as iterproduct
from typing import Any
from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# ─── PAGE CONFIG ───────────────────────────────────────────────
st.set_page_config(
    page_title="Sistem Kelayakan Beasiswa",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="auto"
)

# ─── CUSTOM CSS ────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --page: #08111f;
    --panel: #101d30;
    --panel-soft: #13243a;
    --line: rgba(148, 180, 218, .15);
    --text: #edf5ff;
    --muted: #9db0c8;
    --blue: #56a8ff;
    --cyan: #45d6dc;
    --green: #35c9a1;
    --amber: #f3b65b;
    --red: #ff747d;
}

html, body, [class*="css"], [data-testid="stAppViewContainer"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    color: var(--text);
    background:
        radial-gradient(ellipse at 78% 0%, rgba(34, 105, 170, .17), transparent 32%),
        radial-gradient(ellipse at 0% 46%, rgba(32, 75, 128, .12), transparent 34%),
        var(--page);
}
header[data-testid="stHeader"] {
    background: rgba(8, 17, 31, .82);
    backdrop-filter: blur(14px);
}
[data-testid="stToolbar"] { right: 1rem; }

.main .block-container {
    max-width: 1580px;
    padding: 2rem 2.35rem 2.8rem;
}

/* Sidebar: lebih ringkas dan terstruktur */
section[data-testid="stSidebar"] {
    width: 338px !important;
    min-width: 300px !important;
    background: linear-gradient(180deg, #101d30 0%, #0c1728 100%);
    border-right: 1px solid rgba(110, 160, 220, .17);
}
section[data-testid="stSidebar"] > div {
    width: 338px !important;
    background: transparent;
}
[data-testid="stSidebarContent"] {
    padding: 1.15rem 1.05rem 1.5rem;
}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: .72rem; }
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #eaf4ff !important;
    font-family: 'Space Grotesk', sans-serif;
    letter-spacing: -.02em;
}
[data-testid="stSidebar"] h3 {
    font-size: .98rem !important;
    margin: .35rem 0 .1rem;
}
.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 15px 14px;
    margin: 0 0 8px;
    border: 1px solid rgba(103, 168, 235, .2);
    border-radius: 15px;
    background: linear-gradient(135deg, rgba(54, 126, 207, .18), rgba(18, 41, 68, .62));
}
.sidebar-brand-icon {
    width: 42px;
    height: 42px;
    flex: 0 0 42px;
    display: grid;
    place-items: center;
    border-radius: 12px;
    background: linear-gradient(135deg, #236bb5, #37b8ca);
    font-size: 1.25rem;
}
.sidebar-brand-name { color: #f4f8ff; font: 700 1.02rem 'Space Grotesk', sans-serif; }
.sidebar-brand-caption { color: #9bb2ce; font-size: .72rem; margin-top: 2px; }

/* Header utama */
.hero-shell {
    position: relative;
    overflow: hidden;
    padding: 27px 30px 25px;
    border: 1px solid rgba(111, 169, 228, .2);
    border-radius: 21px;
    background: linear-gradient(115deg, rgba(20, 48, 78, .96), rgba(13, 31, 52, .94) 58%, rgba(15, 46, 65, .93));
    box-shadow: 0 16px 42px rgba(0, 0, 0, .16);
    margin-bottom: 1.35rem;
}
.hero-shell:after {
    content: '';
    position: absolute;
    width: 260px;
    height: 260px;
    right: -65px;
    top: -145px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(69, 214, 220, .19), transparent 68%);
    pointer-events: none;
}
.hero-kicker {
    color: #72c9e8;
    font-size: .72rem;
    font-weight: 700;
    letter-spacing: .16em;
    text-transform: uppercase;
    margin-bottom: 9px;
}
.hero-title {
    color: #f3f8ff;
    font: 700 clamp(1.65rem, 3vw, 2.35rem)/1.15 'Space Grotesk', sans-serif;
    letter-spacing: -.045em;
}
.hero-description {
    color: #aec2da;
    font-size: .94rem;
    margin-top: 9px;
    max-width: 760px;
    line-height: 1.6;
}
.hero-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-top: 17px; }
.hero-chip {
    display: inline-flex;
    align-items: center;
    border: 1px solid rgba(100, 185, 231, .25);
    background: rgba(49, 123, 181, .16);
    color: #bdeaff;
    border-radius: 999px;
    padding: 5px 11px;
    font-size: .72rem;
    font-weight: 600;
}
.hero-chip strong { color: #fff; margin-left: 5px; }

/* Tipografi dan permukaan */
h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif;
    letter-spacing: -.025em;
}
h1 {
    color: #eff7ff !important;
    font-size: 2rem !important;
    font-weight: 700 !important;
}
h2 { color: #c9e4ff !important; }
h3 { color: #d7eaff !important; }
p, li { color: #d2dfef; }
[data-testid="stCaptionContainer"] p,
.stCaption { color: var(--muted) !important; }
.divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(99, 158, 219, .32), transparent);
    margin: 19px 0;
}

/* Kartu statistik */
.metric-card {
    height: auto;
    min-height: 118px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 7px;
    padding: 16px 18px;
    text-align: left;
    border: 1px solid rgba(103, 162, 223, .2);
    border-radius: 16px;
    background: linear-gradient(145deg, rgba(20, 43, 69, .96), rgba(14, 31, 51, .96));
    box-shadow: 0 9px 24px rgba(0, 0, 0, .12);
    transition: transform .18s ease, border-color .18s ease, box-shadow .18s ease;
}
/* Kartu ringkasan rule dibuat lebih pendek agar tidak mendominasi halaman. */
.rule-summary-card { min-height: 112px; padding: 14px 17px; }
.rule-summary-card h4 { min-height: 0; margin-bottom: 5px !important; }
.rule-summary-card h2 { font-size: clamp(1.4rem, 2vw, 1.75rem) !important; }
.rule-table-gap { height: 26px; }
.rule-table-subtitle { color: #9db0c8; font-size: .82rem; margin: -2px 0 12px; }
.rule-table-bottom-gap { height: 10px; }
.metric-card:hover {
    transform: translateY(-2px);
    border-color: rgba(86, 168, 255, .48);
    box-shadow: 0 13px 28px rgba(0, 0, 0, .2);
}
.metric-card h4 {
    color: #9fb8d5 !important;
    font: 600 .82rem/1.35 'DM Sans', sans-serif !important;
    letter-spacing: .01em;
    margin: 0 !important;
    min-height: 2.2em;
}
.metric-card h2 {
    font: 700 clamp(1.45rem, 2.2vw, 1.9rem)/1.1 'Space Grotesk', sans-serif !important;
    margin: 0 !important;
}
[data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(20, 43, 69, .96), rgba(14, 31, 51, .96));
    border: 1px solid rgba(103, 162, 223, .2);
    border-radius: 15px;
    padding: 14px 16px;
}

/* Status, nilai dan panel informasi */
.badge-diterima, .badge-dipertimbangkan, .badge-ditolak {
    display: inline-block;
    padding: 10px 19px;
    border-radius: 999px;
    font-size: 1rem;
    font-weight: 700;
    letter-spacing: .025em;
}
.badge-diterima { color: #d8fff3; background: rgba(31, 172, 133, .2); border: 1px solid rgba(53, 201, 161, .48); }
.badge-dipertimbangkan { color: #fff0d3; background: rgba(210, 144, 45, .2); border: 1px solid rgba(243, 182, 91, .5); }
.badge-ditolak { color: #ffe0e2; background: rgba(208, 65, 76, .2); border: 1px solid rgba(255, 116, 125, .48); }
.badge-belum-dihitung { color: #dbe7f5; background: rgba(148, 163, 184, .14); border: 1px solid rgba(148, 163, 184, .35); }
.score-big {
    font: 700 clamp(2.8rem, 5vw, 4.1rem)/1 'Space Grotesk', sans-serif;
    color: #67caff;
    background: linear-gradient(100deg, #66b7ff, #52e0df);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.grade-pill {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: .78rem;
    font-weight: 700;
    margin-left: 7px;
}
.grade-a { background: rgba(53,201,161,.14); color: #62e0bd; border: 1px solid rgba(53,201,161,.5); }
.grade-b { background: rgba(86,168,255,.14); color: #82c3ff; border: 1px solid rgba(86,168,255,.5); }
.grade-c { background: rgba(243,182,91,.14); color: #ffd08a; border: 1px solid rgba(243,182,91,.5); }
.grade-d { background: rgba(255,116,125,.14); color: #ff9da3; border: 1px solid rgba(255,116,125,.5); }
.grade-f { background: rgba(208,65,76,.16); color: #ff858e; border: 1px solid rgba(255,116,125,.5); }
.info-box, .warning-box, .admin-box {
    padding: 12px 15px;
    margin: 8px 0;
    border-radius: 0 11px 11px 0;
    font-size: .88rem;
    line-height: 1.55;
}
.info-box { color: #c6e4ff; background: rgba(71, 151, 220, .1); border-left: 3px solid #56a8ff; }
.warning-box { color: #ffdda8; background: rgba(243, 182, 91, .1); border-left: 3px solid #f3b65b; }
.admin-box { color: #d9d0ff; background: rgba(136, 111, 220, .1); border: 1px solid rgba(159, 139, 236, .28); border-radius: 12px; }

/* Form control */
label, [data-testid="stWidgetLabel"] p { color: #c8d9eb !important; font-weight: 600; }
input, textarea, [data-baseweb="select"] > div {
    color: #edf5ff !important;
}
[data-baseweb="input"] > div,
[data-baseweb="textarea"] > div,
[data-baseweb="select"] > div {
    background: #0b1728 !important;
    border: 1px solid rgba(123, 164, 208, .24) !important;
    border-radius: 10px !important;
}
[data-baseweb="input"] > div:focus-within,
[data-baseweb="textarea"] > div:focus-within,
[data-baseweb="select"] > div:focus-within {
    border-color: #56a8ff !important;
    box-shadow: 0 0 0 2px rgba(86, 168, 255, .13) !important;
}
.stSlider label { color: #c8d9eb !important; font-size: .88rem !important; }
[data-testid="stCheckbox"] label { color: #d5e3f3 !important; }
[data-baseweb="tag"] { background: rgba(65, 145, 215, .24) !important; border: 1px solid rgba(86, 168, 255, .32) !important; }
[data-testid="stMultiSelect"] [data-baseweb="select"] > div { min-height: 2.8rem; }
.stButton > button, .stDownloadButton > button {
    min-height: 2.75rem;
    border-radius: 11px;
    font-weight: 700;
    border: 1px solid rgba(112, 170, 225, .25);
    transition: transform .16s ease, box-shadow .16s ease, filter .16s ease;
}
.stButton > button[kind="primary"] {
    color: #071425;
    background: linear-gradient(100deg, #62b5ff, #55d4dc);
    border: none;
    box-shadow: 0 8px 22px rgba(55, 159, 211, .2);
}
.stButton > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-1px);
    filter: brightness(1.06);
    box-shadow: 0 9px 22px rgba(0, 0, 0, .2);
}

/* Navigasi tab */
.stTabs [data-baseweb="tab-list"] {
    gap: 7px;
    border-bottom: 1px solid rgba(123, 164, 208, .18);
    padding: 0 0 8px;
}
.stTabs [data-baseweb="tab"] {
    height: auto;
    padding: 10px 14px;
    border-radius: 10px;
    color: #9fb4cc;
    background: rgba(17, 35, 57, .66);
    border: 1px solid transparent;
    font-weight: 600;
}
.stTabs [aria-selected="true"] {
    color: #e9f6ff !important;
    background: rgba(67, 139, 204, .2) !important;
    border-color: rgba(86, 168, 255, .32) !important;
}
.stTabs [data-baseweb="tab-highlight"] { background: #59b9e8; }
.stTabs [data-baseweb="tab-border"] { background: transparent; }

/* Tabel dan grafik */
[data-testid="stDataFrame"], [data-testid="stTable"] {
    width: 100%;
    border: 1px solid rgba(123, 164, 208, .15);
    border-radius: 12px;
    overflow: hidden;
}
[data-testid="stPlotlyChart"] {
    min-width: 0;
    padding: 5px;
    border: 1px solid rgba(123, 164, 208, .12);
    border-radius: 14px;
    background: rgba(13, 28, 46, .34);
}
details[data-testid="stExpander"] {
    border: 1px solid rgba(123, 164, 208, .17);
    border-radius: 12px;
    background: rgba(14, 30, 49, .55);
}
.footer {
    text-align: center;
    color: #8299b5;
    font-size: .76rem;
    padding: 18px 0 8px;
}

/* Tablet: kartu dan kolom menjadi dua kolom */
@media (max-width: 1050px) {
    .main .block-container { padding-left: 1.35rem; padding-right: 1.35rem; }
    [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: .8rem; }
    [data-testid="stHorizontalBlock"] > [data-testid="column"] {
        min-width: calc(50% - .45rem) !important;
        flex: 1 1 calc(50% - .45rem) !important;
    }
}

/* Ponsel: satu kolom, sidebar tidak memaksa lebar halaman */
@media (max-width: 640px) {
    .main .block-container { padding: 1rem .85rem 1.6rem; }
    .hero-shell { padding: 21px 18px; border-radius: 16px; }
    .hero-description { font-size: .85rem; }
    .hero-chip { font-size: .67rem; }
    h1 { font-size: 1.55rem !important; line-height: 1.2 !important; }
    h2 { font-size: 1.3rem !important; }
    h3 { font-size: 1.08rem !important; }
    .score-big { font-size: 2.8rem; }
    .metric-card { min-height: 108px; padding: 14px; }
    .metric-card h4 { font-size: .76rem !important; min-height: 0; }
    .metric-card h2 { font-size: 1.45rem !important; }
    .badge-diterima, .badge-dipertimbangkan, .badge-ditolak {
        font-size: .86rem; padding: 9px 13px; white-space: normal; text-align: center;
    }
    .info-box, .warning-box, .admin-box { padding: 10px 12px; font-size: .82rem; }
    [data-testid="stHorizontalBlock"] { gap: .55rem; }
    [data-testid="stHorizontalBlock"] > [data-testid="column"] {
        min-width: 100% !important;
        flex: 1 1 100% !important;
    }
    .stTabs [data-baseweb="tab-list"] { overflow-x: auto; flex-wrap: nowrap; }
    .stTabs [data-baseweb="tab"] { white-space: nowrap; padding: 9px 11px; font-size: .78rem; }
    section[data-testid="stSidebar"] { min-width: 0 !important; }
    section[data-testid="stSidebar"] > div { width: min(88vw, 338px) !important; }
}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# PURE-PYTHON FUZZY CORE (digabung dari spk_core.py)
# ══════════════════════════════════════════════════════════════

APP_NAME = "SPK Fuzzy Decision Studio Lite"
APP_VERSION = "2.8.1-spacing-refresh"
CONFIG_VERSION = 3
MAX_RULES = 2500
MAX_UPLOAD_MB = 200
TERM_LABELS: dict[int, list[str]] = {
    2: ["Rendah", "Tinggi"],
    3: ["Rendah", "Sedang", "Tinggi"],
    4: ["Sangat Rendah", "Rendah", "Tinggi", "Sangat Tinggi"],
    5: ["Sangat Rendah", "Rendah", "Sedang", "Tinggi", "Sangat Tinggi"],
}
DEFAULT_OUTPUT_LABELS = ["Rendah", "Sedang", "Tinggi"]


def safe_key(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_]+", "_", str(value))[:45] or "kolom"


def _is_missing(value: Any) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")


def _to_float(value: Any) -> float | None:
    if _is_missing(value) or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        number = float(value)
    else:
        text = str(value).strip().replace(" ", "")
        # Decimal comma is supported; thousands separators are intentionally
        # not guessed because 1,234 can be ambiguous across locales.
        if text.count(",") == 1 and "." not in text:
            text = text.replace(",", ".")
        try:
            number = float(text)
        except (TypeError, ValueError):
            return None
    return number if math.isfinite(number) else None


def normalize_column_names(headers: list[str]) -> list[str]:
    seen: dict[str, int] = {}
    output: list[str] = []
    for index, raw in enumerate(headers):
        name = str(raw).strip() or f"Kolom_{index + 1}"
        seen[name] = seen.get(name, 0) + 1
        output.append(name if seen[name] == 1 else f"{name}_{seen[name]}")
    return output


def parse_csv_bytes(raw: bytes) -> list[dict[str, Any]]:
    """Read UTF-8/CP1252 CSV using comma, semicolon, tab or pipe delimiters."""
    if not raw:
        raise ValueError("File CSV masih kosong.")
    decoded = None
    errors: list[str] = []
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            decoded = raw.decode(encoding)
            break
        except UnicodeDecodeError as exc:
            errors.append(str(exc))
    if decoded is None:
        raise ValueError("Encoding CSV belum didukung. Simpan ulang sebagai CSV UTF-8.")
    sample = decoded[:8192]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        delimiter = dialect.delimiter
    except csv.Error:
        first_line = next((line for line in decoded.splitlines() if line.strip()), "")
        delimiter = max((",", ";", "\t", "|"), key=lambda item: first_line.count(item))
    reader = csv.reader(io.StringIO(decoded, newline=""), delimiter=delimiter)
    try:
        raw_headers = next(reader)
    except StopIteration:
        raise ValueError("CSV tidak memiliki baris judul kolom.") from None
    headers = normalize_column_names(raw_headers)
    rows: list[dict[str, Any]] = []
    for line_number, values in enumerate(reader, start=2):
        if not values or all(not str(value).strip() for value in values):
            continue
        # Extend/truncate malformed rows in a predictable way.
        if len(values) < len(headers):
            values += [""] * (len(headers) - len(values))
        elif len(values) > len(headers):
            values = values[:len(headers)]
        rows.append({header: (value.strip() if value.strip() != "" else None) for header, value in zip(headers, values)})
    if not headers:
        raise ValueError("CSV tidak memiliki kolom.")
    return rows


def normalize_numeric_columns(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not rows:
        return rows
    columns = list(rows[0].keys())
    converted_by_column: dict[str, list[float | None]] = {}
    for column in columns:
        original = [row.get(column) for row in rows]
        nonmissing = [value for value in original if not _is_missing(value)]
        parsed = [_to_float(value) for value in original]
        valid_count = sum(value is not None for value in parsed)
        ratio = valid_count / len(nonmissing) if nonmissing else 0.0
        distinct = {value for value in parsed if value is not None}
        if nonmissing and ratio >= 0.90 and len(distinct) > 1:
            converted_by_column[column] = parsed
    output: list[dict[str, Any]] = []
    for row_index, row in enumerate(rows):
        new_row = dict(row)
        for column, parsed_values in converted_by_column.items():
            new_row[column] = parsed_values[row_index]
        output.append(new_row)
    return output


def numeric_values(rows: list[dict[str, Any]], column: str) -> list[float]:
    return [number for row in rows if (number := _to_float(row.get(column))) is not None]


def is_probable_id(column: str, rows: list[dict[str, Any]]) -> bool:
    name = str(column).strip().lower()
    if (name in {"id", "no", "nomor", "index", "kode"}
            or re.search(r"(^|[_\s-])(id|kode|nomor|no|index)([_\s-]|$)", name)
            or name.startswith("unnamed")):
        return True
    values = numeric_values(rows, column)
    if len(values) >= 20 and len(set(values)) / len(values) > 0.98:
        return all(values[i] <= values[i + 1] for i in range(len(values) - 1)) or all(
            values[i] >= values[i + 1] for i in range(len(values) - 1)
        )
    return False


def profile_dataset(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not rows:
        return []
    output = []
    for column in rows[0].keys():
        raw_values = [row.get(column) for row in rows]
        numbers = numeric_values(rows, column)
        nonmissing = [value for value in raw_values if not _is_missing(value)]
        is_numeric = bool(nonmissing) and len(numbers) / len(nonmissing) >= 0.90 and len(set(numbers)) > 1
        output.append({
            "Nama kolom": str(column),
            "Jenis data": "Angka" if is_numeric else "Teks/kategori",
            "Data terisi": len(nonmissing),
            "Kosong": len(raw_values) - len(nonmissing),
            "Nilai berbeda": len({str(value) for value in nonmissing}),
            "Nilai terkecil": round(min(numbers), 4) if is_numeric and numbers else "—",
            "Nilai terbesar": round(max(numbers), 4) if is_numeric and numbers else "—",
            "Mungkin ID": "Ya" if is_probable_id(column, rows) else "Tidak",
        })
    return output


def triangular_mf(x: float, a: float, b: float, c: float) -> float:
    """Triangular membership function, including left/right shoulder forms."""
    try:
        value = float(x)
        a, b, c = float(a), float(b), float(c)
    except (TypeError, ValueError):
        return 0.0
    if not all(math.isfinite(v) for v in (value, a, b, c)) or not (a <= b <= c):
        return 0.0
    if a == b == c:
        return 1.0 if value == a else 0.0
    if a == b and value <= b:
        return 1.0
    if c == b and value >= b:
        return 1.0
    if value == b:
        return 1.0
    if value < b:
        return max(0.0, min(1.0, (value - a) / (b - a))) if b != a else 1.0
    return max(0.0, min(1.0, (c - value) / (c - b))) if c != b else 1.0


def trapezoidal_mf(x: float, a: float, b: float, c: float, d: float) -> float:
    """Trapezoidal membership function with valid shoulder support."""
    try:
        value = float(x)
        a, b, c, d = float(a), float(b), float(c), float(d)
    except (TypeError, ValueError):
        return 0.0
    if not all(math.isfinite(v) for v in (value, a, b, c, d)) or not (a <= b <= c <= d):
        return 0.0
    if value < a or value > d:
        return 0.0
    if a == b and value <= b:
        return 1.0
    if value < b:
        return (value - a) / (b - a) if b > a else 1.0
    if value <= c:
        return 1.0
    if c == d and value >= c:
        return 1.0
    return (d - value) / (d - c) if d > c else 1.0


def membership_degree(x: float, term: dict[str, Any]) -> float:
    """Evaluate a triangular or trapezoidal input membership set."""
    shape = str(term.get("type", "trimf")).lower()
    if shape in {"trapmf", "trapezoid", "trapezoidal"}:
        d = term.get("d", term.get("c"))
        return trapezoidal_mf(x, float(term["a"]), float(term["b"]), float(term["c"]), float(d))
    return triangular_mf(x, float(term["a"]), float(term["b"]), float(term["c"]))


def default_membership_table(minimum: float, maximum: float, count: int) -> list[dict[str, Any]]:
    if count not in TERM_LABELS:
        raise ValueError("Jumlah kategori harus 2 sampai 5.")
    if not math.isfinite(minimum):
        minimum = 0.0
    if not math.isfinite(maximum) or maximum <= minimum:
        maximum = minimum + 1.0
    centers = [minimum + (maximum - minimum) * i / max(count - 1, 1) for i in range(count)]
    interval = (maximum - minimum) / max(count - 1, 1)
    output = []
    for index, center in enumerate(centers):
        a = minimum if index == 0 else max(minimum, center - interval)
        c = maximum if index == count - 1 else min(maximum, center + interval)
        output.append({"label": TERM_LABELS[count][index], "type": "trimf", "a": float(a), "b": float(center), "c": float(c)})
    return output


def clean_membership_table(rows: list[dict[str, Any]], domain_min: float, domain_max: float) -> list[dict[str, Any]]:
    terms = []
    for row in rows:
        label = str(row.get("label", row.get("Kategori", ""))).strip()
        shape = str(row.get("type", "trimf")).lower()
        try:
            a, b, c = float(row["a"]), float(row["b"]), float(row["c"])
            if shape in {"trapmf", "trapezoid", "trapezoidal"}:
                d = float(row["d"])
                points = (a, b, c, d)
                valid = domain_min <= a <= b <= c <= d <= domain_max
                if label and all(math.isfinite(value) for value in points) and valid:
                    terms.append({"label": label, "type": "trapmf", "a": a, "b": b, "c": c, "d": d})
            else:
                points = (a, b, c)
                valid = domain_min <= a <= b <= c <= domain_max
                if label and all(math.isfinite(value) for value in points) and valid:
                    terms.append({"label": label, "type": "trimf", "a": a, "b": b, "c": c})
        except (KeyError, TypeError, ValueError):
            continue
    return terms


def terms_cover_domain(terms: list[dict[str, Any]], domain_min: float, domain_max: float) -> bool:
    if not terms or domain_max < domain_min:
        return False
    if domain_max == domain_min:
        return any(membership_degree(domain_min, term) > 1e-9 for term in terms)
    for index in range(501):
        value = domain_min + (domain_max - domain_min) * index / 500
        if max(membership_degree(value, term) for term in terms) <= 1e-9:
            return False
    return True


# Exact 27-rule model copied from the uploaded testing.ipynb model, not the
# two conflicting rows in the older SPK.py application file.
BEASISWA_RULES = {
    ("rendah", "banyak", "kurang"): "ditolak",
    ("rendah", "banyak", "cukup"): "ditolak",
    ("rendah", "banyak", "banyak"): "ditolak",
    ("rendah", "sedang", "kurang"): "ditolak",
    ("rendah", "sedang", "cukup"): "ditolak",
    ("rendah", "sedang", "banyak"): "ditolak",
    ("rendah", "sedikit", "kurang"): "ditolak",
    ("rendah", "sedikit", "cukup"): "ditolak",
    ("rendah", "sedikit", "banyak"): "ditolak",
    ("cukup", "banyak", "kurang"): "ditolak",
    ("cukup", "banyak", "cukup"): "ditolak",
    ("cukup", "banyak", "banyak"): "ditolak",
    ("cukup", "sedang", "kurang"): "ditolak",
    ("cukup", "sedang", "cukup"): "dipertimbangkan",
    ("cukup", "sedang", "banyak"): "dipertimbangkan",
    ("cukup", "sedikit", "kurang"): "ditolak",
    ("cukup", "sedikit", "cukup"): "dipertimbangkan",
    ("cukup", "sedikit", "banyak"): "diterima",
    ("tinggi", "banyak", "kurang"): "ditolak",
    ("tinggi", "banyak", "cukup"): "dipertimbangkan",
    ("tinggi", "banyak", "banyak"): "dipertimbangkan",
    ("tinggi", "sedang", "kurang"): "dipertimbangkan",
    ("tinggi", "sedang", "cukup"): "dipertimbangkan",
    ("tinggi", "sedang", "banyak"): "diterima",
    ("tinggi", "sedikit", "kurang"): "dipertimbangkan",
    ("tinggi", "sedikit", "cukup"): "diterima",
    ("tinggi", "sedikit", "banyak"): "diterima",
}


def beasiswa_input_memberships() -> dict[str, dict[str, Any]]:
    """Original trapezoid/triangle parameters from testing.ipynb."""
    return {
        "GPA": {"terms": [
            {"label": "Rendah", "type": "trapmf", "a": 0, "b": 0, "c": 2, "d": 2.5},
            {"label": "Cukup", "type": "trimf", "a": 2, "b": 2.75, "c": 3.5},
            {"label": "Tinggi", "type": "trapmf", "a": 3, "b": 3.5, "c": 4, "d": 4},
        ]},
        "Absences": {"terms": [
            {"label": "Sedikit", "type": "trapmf", "a": 0, "b": 0, "c": 5, "d": 12},
            {"label": "Sedang", "type": "trimf", "a": 8, "b": 15, "c": 22},
            {"label": "Banyak", "type": "trapmf", "a": 18, "b": 25, "c": 30, "d": 30},
        ]},
        "StudyTimeWeekly": {"terms": [
            {"label": "Kurang", "type": "trapmf", "a": 0, "b": 0, "c": 4, "d": 8},
            {"label": "Cukup", "type": "trimf", "a": 6, "b": 11, "c": 15},
            {"label": "Banyak", "type": "trapmf", "a": 13, "b": 18, "c": 20, "d": 20},
        ]},
    }


def beasiswa_reference_rule_table(selected_vars: list[str], mf_configs: dict[str, dict[str, Any]],
                                  output_labels: list[str]) -> list[dict[str, str]]:
    required = {"GPA", "Absences", "StudyTimeWeekly"}
    if set(selected_vars) != required or len(selected_vars) != 3:
        raise ValueError("Model beasiswa acuan membutuhkan tepat tiga variabel: GPA, Absences, dan StudyTimeWeekly.")
    if len(output_labels) != 3:
        raise ValueError("Model beasiswa membutuhkan tiga nama keputusan.")
    for name in required:
        terms = mf_configs.get(name, {}).get("terms", [])
        if len(terms) != 3:
            raise ValueError(f"Variabel {name} harus memiliki tiga kategori untuk model beasiswa acuan.")
        try:
            centers = [float(term["b"]) for term in terms]
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"Titik tengah kategori pada {name} tidak valid.") from None
        if centers != sorted(centers) or len(set(centers)) != 3:
            raise ValueError(f"Kategori {name} harus disusun dari nilai terendah ke tertinggi.")
    gpa_terms = mf_configs["GPA"]["terms"]
    abs_terms = mf_configs["Absences"]["terms"]
    study_terms = mf_configs["StudyTimeWeekly"]["terms"]
    # Map terms by numeric order: GPA min→max; absences few→many; study time low→high.
    gpa_map = dict(zip(("rendah", "cukup", "tinggi"), [term["label"] for term in gpa_terms]))
    abs_map = dict(zip(("sedikit", "sedang", "banyak"), [term["label"] for term in abs_terms]))
    study_map = dict(zip(("kurang", "cukup", "banyak"), [term["label"] for term in study_terms]))
    output_map = {"ditolak": output_labels[0], "dipertimbangkan": output_labels[1], "diterima": output_labels[2]}
    rows: list[dict[str, str]] = []
    for key, decision in BEASISWA_RULES.items():
        canonical = {"GPA": gpa_map[key[0]], "Absences": abs_map[key[1]], "StudyTimeWeekly": study_map[key[2]]}
        row = {name: canonical[name] for name in selected_vars}
        row["Keputusan"] = output_map[decision]
        rows.append(row)
    return rows


def cartesian_rule_table(selected_vars: list[str], mf_configs: dict[str, dict[str, Any]], directions: dict[str, str],
                         output_labels: list[str], lower_ratio: float, upper_ratio: float,
                         max_rules: int = MAX_RULES) -> list[dict[str, str]]:
    """Generate an initial equal-weight ordinal suggestion; expert review is still required."""
    if not selected_vars:
        raise ValueError("Pilih minimal satu kriteria/variabel terlebih dahulu.")
    if len(set(selected_vars)) != len(selected_vars):
        raise ValueError("Variabel penilaian tidak boleh dipilih lebih dari sekali.")
    if len(output_labels) != 3 or len({str(x).casefold() for x in output_labels}) != 3:
        raise ValueError("Tiga nama keputusan yang berbeda harus tersedia.")
    labels_by_var = [[term["label"] for term in mf_configs[var]["terms"]] for var in selected_vars]
    if any(len(labels) < 2 or len(set(labels)) != len(labels) for labels in labels_by_var):
        raise ValueError("Setiap variabel harus memiliki minimal dua kategori yang namanya berbeda.")
    for variable in selected_vars:
        terms = mf_configs[variable]["terms"]
        try:
            centers = [float(term["b"]) for term in terms]
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"Titik pusat kategori '{variable}' tidak valid.") from None
        if any(not math.isfinite(value) for value in centers) or centers != sorted(centers) or len(set(centers)) != len(centers):
            raise ValueError(f"Urutan kategori '{variable}' harus dari nilai terendah ke tertinggi dan titik pusatnya tidak boleh sama.")
    total_rules = math.prod(len(labels) for labels in labels_by_var)
    if total_rules > max_rules:
        raise ValueError(f"Pilihan ini menghasilkan {total_rules:,} aturan. Batas yang disarankan {max_rules:,}. Kurangi jumlah kriteria atau kategori agar aplikasi tetap ringan.")
    rows = []
    for combination in product(*labels_by_var):
        qualities = []
        for variable_index, (variable, label) in enumerate(zip(selected_vars, combination)):
            labels = labels_by_var[variable_index]
            rank = labels.index(label) / max(len(labels) - 1, 1)
            if directions.get(variable, "Positif") == "Negatif":
                rank = 1.0 - rank
            qualities.append(rank)
        average = sum(qualities) / len(qualities) if qualities else 0.0
        decision = output_labels[0] if average < lower_ratio else output_labels[1] if average <= upper_ratio else output_labels[2]
        row = dict(zip(selected_vars, combination))
        row["Keputusan"] = decision
        rows.append(row)
    return rows


def validate_rule_base(selected_vars: list[str], mf_configs: dict[str, dict[str, Any]],
                       rules: list[dict[str, Any]], output_labels: list[str], max_rules: int = MAX_RULES) -> None:
    """Require one unique rule for every Cartesian antecedent combination."""
    if not selected_vars or len(set(selected_vars)) != len(selected_vars):
        raise ValueError("Daftar variabel kosong atau memiliki pilihan ganda.")
    labels_by_var = []
    for variable in selected_vars:
        terms = mf_configs.get(variable, {}).get("terms", [])
        labels = [str(term.get("label", "")) for term in terms]
        if len(labels) < 2 or any(not label for label in labels) or len(labels) != len(set(labels)):
            raise ValueError(f"Kategori untuk variabel '{variable}' belum valid.")
        labels_by_var.append(labels)
    expected = math.prod(len(labels) for labels in labels_by_var)
    if expected > max_rules:
        raise ValueError(f"Basis aturan memiliki {expected:,} kombinasi, melebihi batas {max_rules:,}.")
    if len(rules) != expected:
        raise ValueError(f"Basis aturan belum lengkap: seharusnya {expected} aturan, tetapi ditemukan {len(rules)}. Buat ulang atau lengkapi aturan.")
    seen: set[tuple[str, ...]] = set()
    valid_outputs = set(output_labels)
    allowed = [set(labels) for labels in labels_by_var]
    for index, rule in enumerate(rules, start=1):
        try:
            key = tuple(str(rule[var]) for var in selected_vars)
            decision = str(rule["Keputusan"])
        except (KeyError, TypeError):
            raise ValueError(f"Aturan nomor {index} tidak lengkap.") from None
        if any(value not in allowed[position] for position, value in enumerate(key)):
            raise ValueError(f"Aturan nomor {index} memakai kategori yang tidak dikenal.")
        if decision not in valid_outputs:
            raise ValueError(f"Keputusan pada aturan nomor {index} tidak dikenal.")
        if key in seen:
            raise ValueError(f"Ada kombinasi kondisi ganda pada aturan nomor {index}.")
        seen.add(key)


def output_membership(label_index: int, x: float, lower: float, upper: float,
                      output_profile: str = "standard") -> float:
    """Mamdani output sets. Beasiswa profile matches uploaded testing.ipynb."""
    if output_profile == "beasiswa_reference":
        if label_index == 0:
            return trapezoidal_mf(x, 0, 0, 30, 50)
        if label_index == 1:
            return triangular_mf(x, 40, 60, 80)
        return trapezoidal_mf(x, 70, 85, 100, 100)
    if label_index == 0:
        return triangular_mf(x, 0.0, 0.0, lower)
    if label_index == 1:
        return triangular_mf(x, lower, (lower + upper) / 2.0, upper)
    return triangular_mf(x, upper, 100.0, 100.0)


def _trapz(values: list[float], step: float) -> float:
    if len(values) < 2:
        return 0.0
    return sum((values[i] + values[i + 1]) * 0.5 * step for i in range(len(values) - 1))


def tsukamoto_consequent_membership(label_index: int, z_value: float, lower: float, upper: float) -> float:
    """Monotonic Tsukamoto consequent membership for low/middle/high output sets.

    Low is monotonically decreasing on [0, lower]; middle is increasing on
    [lower, upper]; high is increasing on [upper, 100]. The sets are extended
    with constant shoulders outside their ramps, so each is monotonic on the
    complete 0..100 output universe.
    """
    z = max(0.0, min(100.0, float(z_value)))
    if label_index == 0:
        return 1.0 if z <= 0.0 else 0.0 if z >= lower else (lower - z) / lower
    if label_index == 1:
        return 0.0 if z <= lower else 1.0 if z >= upper else (z - lower) / (upper - lower)
    if label_index == 2:
        return 0.0 if z <= upper else 1.0 if z >= 100.0 else (z - upper) / (100.0 - upper)
    raise ValueError("Indeks konsekuen Tsukamoto harus 0, 1, atau 2.")


def tsukamoto_inverse(label_index: int, alpha: float, lower: float, upper: float) -> float:
    """Invert a monotonic output membership function to obtain crisp z."""
    strength = max(0.0, min(1.0, float(alpha)))
    if label_index == 0:
        return lower * (1.0 - strength)
    if label_index == 1:
        return lower + (upper - lower) * strength
    if label_index == 2:
        return upper + (100.0 - upper) * strength
    raise ValueError("Indeks konsekuen Tsukamoto harus 0, 1, atau 2.")


def default_sugeno_constants(lower: float, upper: float) -> list[float]:
    """Representative zero-order consequents, centered within each decision band."""
    return [lower / 2.0, (lower + upper) / 2.0, (upper + 100.0) / 2.0]


def validate_sugeno_constants(constants: list[float], lower: float, upper: float) -> list[float]:
    if len(constants) != 3:
        raise ValueError("Sugeno orde-nol membutuhkan tiga konstanta konsekuen.")
    try:
        values = [float(value) for value in constants]
    except (TypeError, ValueError):
        raise ValueError("Konstanta Sugeno harus berupa angka.") from None
    if not all(math.isfinite(value) for value in values):
        raise ValueError("Konstanta Sugeno harus berupa angka yang valid.")
    if not (0 <= values[0] < lower <= values[1] <= upper < values[2] <= 100):
        raise ValueError(
            "Posisi konstanta Sugeno harus sesuai zona keputusan: konstanta rendah di bawah batas bawah, "
            "konstanta sedang di antara kedua batas, dan konstanta tinggi di atas batas atas."
        )
    return values


def evaluate_fuzzy(data: list[dict[str, Any]], selected_vars: list[str], mf_configs: dict[str, dict[str, Any]],
                   rules: list[dict[str, Any]], method: str, output_labels: list[str], lower_cut: float,
                   upper_cut: float, sugeno_constants: list[float] | None = None,
                   output_profile: str = "standard") -> list[float | None]:
    """Evaluate Mamdani, zero-order Sugeno, or Tsukamoto from a complete rule base.

    AND uses MIN for all three methods. Mamdani uses MIN implication, MAX
    aggregation and numerical centroid. Sugeno is zero-order (constant
    consequent). Tsukamoto uses three monotonic output functions with inverse z.
    """
    if method not in {"Mamdani", "Sugeno", "Tsukamoto"}:
        raise ValueError("Metode fuzzy tidak dikenali.")
    if len(output_labels) != 3 or len({str(label).casefold() for label in output_labels}) != 3:
        raise ValueError("Tiga label keputusan yang berbeda harus tersedia.")
    try:
        lower_cut, upper_cut = float(lower_cut), float(upper_cut)
    except (TypeError, ValueError):
        raise ValueError("Batas keputusan harus berupa angka.") from None
    if not (math.isfinite(lower_cut) and math.isfinite(upper_cut) and 0 < lower_cut < upper_cut < 100):
        raise ValueError("Batas keputusan harus memenuhi 0 < batas bawah < batas atas < 100.")
    if output_profile not in {"standard", "beasiswa_reference"}:
        raise ValueError("Profil fungsi output tidak dikenal.")
    if output_profile == "beasiswa_reference" and (abs(lower_cut - 45.0) > 1e-9 or abs(upper_cut - 70.0) > 1e-9):
        raise ValueError("Profil output beasiswa acuan menggunakan batas keputusan 45 dan 70.")
    constants = None
    if method == "Sugeno":
        constants = validate_sugeno_constants(sugeno_constants or [], lower_cut, upper_cut)
    if not data:
        return []
    if not rules:
        raise ValueError("Basis aturan masih kosong.")
    if not selected_vars or len(selected_vars) != len(set(selected_vars)):
        raise ValueError("Variabel input kosong atau ada pilihan ganda.")

    # Validate every membership term before processing records. Do not silently
    # drop malformed trapezoids or evaluate an incomplete term table.
    clean_configs: dict[str, dict[str, Any]] = {}
    for variable in selected_vars:
        if variable not in mf_configs or not isinstance(mf_configs[variable], dict):
            raise ValueError(f"Pengaturan fungsi keanggotaan untuk '{variable}' tidak ditemukan.")
        raw_terms = mf_configs[variable].get("terms", [])
        if not isinstance(raw_terms, list) or len(raw_terms) < 2:
            raise ValueError(f"Variabel '{variable}' harus memiliki minimal dua kategori.")
        parsed_terms = clean_membership_table(raw_terms, -1e300, 1e300)
        if len(parsed_terms) != len(raw_terms):
            raise ValueError(f"Ada parameter fungsi keanggotaan yang tidak valid pada '{variable}'.")
        if len({term["label"] for term in parsed_terms}) != len(parsed_terms):
            raise ValueError(f"Nama kategori pada '{variable}' tidak boleh sama.")
        clean_configs[variable] = {"terms": parsed_terms}

    validate_rule_base(selected_vars, clean_configs, rules, output_labels)
    term_index = {var: {str(term["label"]): term for term in clean_configs[var]["terms"]} for var in selected_vars}
    parsed_rules: list[tuple[list[dict[str, Any]], int]] = []
    for rule in rules:
        terms = [term_index[var][str(rule[var])] for var in selected_vars]
        consequent = str(rule["Keputusan"])
        parsed_rules.append((terms, output_labels.index(consequent)))

    output_step = 0.25
    universe = [i * output_step for i in range(401)]
    output_mfs = [
        [output_membership(label_index, x, lower_cut, upper_cut, output_profile) for x in universe]
        for label_index in range(3)
    ]
    results: list[float | None] = []
    for row in data:
        strengths: list[tuple[float, int]] = []
        covered = True
        input_values: list[float] = []
        for variable in selected_vars:
            value = _to_float(row.get(variable))
            if value is None:
                covered = False
                break
            terms = clean_configs[variable]["terms"]
            if max(membership_degree(value, term) for term in terms) <= 1e-12:
                covered = False
                break
            input_values.append(value)
        if not covered:
            results.append(None)
            continue

        for terms, consequent_index in parsed_rules:
            memberships = [membership_degree(value, term) for value, term in zip(input_values, terms)]
            # Fuzzy AND = minimum; each fired rule is retained separately.
            alpha = min(memberships) if memberships else 0.0
            if alpha > 1e-12:
                strengths.append((alpha, consequent_index))
        weight_sum = sum(alpha for alpha, _ in strengths)
        if weight_sum <= 1e-12:
            results.append(None)
            continue

        if method == "Sugeno":
            # Zero-order Sugeno: each rule consequent is a fixed singleton z_i.
            assert constants is not None
            numerator = sum(alpha * constants[index] for alpha, index in strengths)
            score = numerator / weight_sum
        elif method == "Tsukamoto":
            # Monotonic consequents over three non-overlapping score bands:
            # low: mu=(L-z)/L; middle: mu=(z-L)/(U-L); high: mu=(z-U)/(100-U).
            # Inverting each membership gives its crisp z_i per rule.
            numerator = 0.0
            for alpha, index in strengths:
                z_value = tsukamoto_inverse(index, alpha, lower_cut, upper_cut)
                numerator += alpha * z_value
            score = numerator / weight_sum
        else:
            # Mamdani: MIN clipping, MAX accumulation, centroid of aggregate.
            aggregated = [0.0] * len(universe)
            for alpha, index in strengths:
                mf = output_mfs[index]
                for position, membership in enumerate(mf):
                    implied = min(alpha, membership)
                    if implied > aggregated[position]:
                        aggregated[position] = implied
            area = _trapz(aggregated, output_step)
            if area <= 1e-12:
                results.append(None)
                continue
            moment = _trapz([x * mu for x, mu in zip(universe, aggregated)], output_step)
            score = moment / area
        results.append(max(0.0, min(100.0, float(score))))
    return results


def classify_scores(scores: list[float | None], labels: list[str], lower: float, upper: float) -> list[str]:
    """Boundary convention: low < lower; middle is [lower, upper]; high > upper."""
    output = []
    for value in scores:
        if value is None or not math.isfinite(float(value)):
            output.append("Belum bisa dihitung")
        elif value < lower:
            output.append(labels[0])
        elif value <= upper:
            output.append(labels[1])
        else:
            output.append(labels[2])
    return output


def configuration_signature(method: str, selected_vars: list[str], directions: dict[str, str],
                             mf_configs: dict[str, dict[str, Any]], output_labels: list[str], lower_cut: float,
                             upper_cut: float, sugeno_constants: list[float], rules: list[dict[str, Any]],
                             output_profile: str = "standard", rule_strategy: str = "equal_weight") -> str:
    payload = {"method": method, "selected_vars": selected_vars, "directions": directions, "mf_configs": mf_configs,
               "output_labels": output_labels, "lower_cut": lower_cut, "upper_cut": upper_cut,
               "sugeno_constants": sugeno_constants, "rules": rules,
               "output_profile": output_profile, "rule_strategy": rule_strategy}
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def available_excel_engine() -> str:
    return "built-in (Python standard library)"


def _excel_col(index: int) -> str:
    label = ""
    while index:
        index, remainder = divmod(index - 1, 26)
        label = chr(65 + remainder) + label
    return label


def _worksheet_xml(headers: list[str], rows: list[dict[str, Any]]) -> str:
    all_rows = [headers] + [[row.get(header) for header in headers] for row in rows]
    xml_rows = []
    for row_index, row in enumerate(all_rows, start=1):
        cells = []
        for col_index, value in enumerate(row, start=1):
            ref = f"{_excel_col(col_index)}{row_index}"
            if value is None or value == "":
                cells.append(f'<c r="{ref}"/>')
            elif isinstance(value, bool):
                cells.append(f'<c r="{ref}" t="b"><v>{1 if value else 0}</v></c>')
            elif isinstance(value, (int, float)) and math.isfinite(float(value)):
                cells.append(f'<c r="{ref}"><v>{value}</v></c>')
            else:
                cells.append(f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{escape(str(value))}</t></is></c>')
        xml_rows.append(f'<row r="{row_index}">' + "".join(cells) + "</row>")
    dimension = f"A1:{_excel_col(max(len(headers), 1))}{max(len(all_rows), 1)}"
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            f'<dimension ref="{dimension}"/><sheetData>{"".join(xml_rows)}</sheetData></worksheet>')


def to_excel_bytes(rows: list[dict[str, Any]], rules: list[dict[str, Any]] | None = None) -> bytes:
    """Build a minimal valid XLSX workbook without native extensions or extra packages."""
    output = io.BytesIO()
    result_headers = list(rows[0].keys()) if rows else []
    rule_headers = list(rules[0].keys()) if rules else []
    sheets = [("Hasil Evaluasi", _worksheet_xml(result_headers, rows))]
    if rules:
        sheets.append(("Basis Rule", _worksheet_xml(rule_headers, rules)))
    workbook_sheets = "".join(
        f'<sheet name="{escape(name)}" sheetId="{index}" r:id="rId{index}"/>'
        for index, (name, _) in enumerate(sheets, start=1)
    )
    workbook = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                f'<sheets>{workbook_sheets}</sheets></workbook>')
    rels = ''.join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1, len(sheets) + 1))
    package_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
                    '</Relationships>')
    workbook_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                     '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + rels + '</Relationships>')
    content_overrides = ''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(1, len(sheets) + 1))
    content_types = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                     '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                     '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                     '<Default Extension="xml" ContentType="application/xml"/>'
                     '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                     + content_overrides + '</Types>')
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", package_rels)
        archive.writestr("xl/workbook.xml", workbook)
        archive.writestr("xl/_rels/workbook.xml.rels", workbook_rels)
        for index, (_, sheet_xml) in enumerate(sheets, start=1):
            archive.writestr(f"xl/worksheets/sheet{index}.xml", sheet_xml)
    return output.getvalue()


def build_project_config(*, dataset_filename: str, method: str, selected_vars: list[str], directions: dict[str, str],
                         mf_configs: dict[str, dict[str, Any]], output_labels: list[str], lower_cut: float,
                         upper_cut: float, sugeno_constants: list[float], id_column: str | None,
                         target_column: str | None, missing_strategy: str,
                         rules: list[dict[str, Any]], output_profile: str = "standard",
                         rule_strategy: str = "equal_weight") -> dict[str, Any]:
    return {"application": APP_NAME, "app_version": APP_VERSION, "config_version": CONFIG_VERSION,
            "dataset_filename": dataset_filename, "method": method, "selected_vars": list(selected_vars),
            "directions": directions, "mf_configs": mf_configs, "output_labels": output_labels,
            "lower_cut": float(lower_cut), "upper_cut": float(upper_cut),
            "sugeno_constants": [float(x) for x in sugeno_constants], "id_column": id_column,
            "target_column": target_column, "missing_strategy": missing_strategy, "rules": rules,
            "output_profile": output_profile, "rule_strategy": rule_strategy}


def validate_project_config(config: Any) -> dict[str, Any]:
    if not isinstance(config, dict):
        raise ValueError("Isi file JSON harus berupa objek konfigurasi SPK.")
    if config.get("application") not in {APP_NAME, None}:
        raise ValueError("File ini bukan konfigurasi dari SPK.")
    version = config.get("config_version", 1)
    if version not in {1, 2, CONFIG_VERSION}:
        raise ValueError(f"Versi konfigurasi ({version}) belum didukung aplikasi ini.")
    if config.get("method", "Mamdani") not in {"Mamdani", "Sugeno", "Tsukamoto"}:
        raise ValueError("Metode dalam file konfigurasi tidak dikenali.")
    selected_vars = config.get("selected_vars", [])
    if not isinstance(selected_vars, list) or not all(isinstance(item, str) for item in selected_vars):
        raise ValueError("Daftar variabel pada file konfigurasi tidak valid.")
    directions, mf_configs = config.get("directions", {}), config.get("mf_configs", {})
    if not isinstance(directions, dict) or not isinstance(mf_configs, dict):
        raise ValueError("Pengaturan arah penilaian atau fungsi keanggotaan tidak valid.")
    for variable, settings in mf_configs.items():
        if not isinstance(variable, str) or not isinstance(settings, dict):
            raise ValueError("Ada pengaturan variabel yang formatnya tidak benar.")
        terms = settings.get("terms", [])
        if not isinstance(terms, list):
            raise ValueError(f"Daftar kategori untuk '{variable}' tidak valid.")
        for term in terms:
            if not isinstance(term, dict) or not isinstance(term.get("label"), str):
                raise ValueError(f"Kategori pada variabel '{variable}' tidak valid.")
            try:
                a, b, c = float(term["a"]), float(term["b"]), float(term["c"])
                if str(term.get("type", "trimf")).lower() == "trapmf":
                    d = float(term["d"])
                    points = (a, b, c, d)
                    valid_order = a <= b <= c <= d
                else:
                    points = (a, b, c)
                    valid_order = a <= b <= c
            except (KeyError, TypeError, ValueError):
                raise ValueError(f"Parameter fungsi keanggotaan pada variabel '{variable}' tidak valid.") from None
            if not all(math.isfinite(v) for v in points) or not valid_order:
                raise ValueError(f"Titik fungsi keanggotaan pada '{variable}' harus berurutan.")
    labels = config.get("output_labels", DEFAULT_OUTPUT_LABELS)
    if not isinstance(labels, list) or len(labels) != 3 or not all(isinstance(item, str) and item.strip() for item in labels):
        raise ValueError("File konfigurasi harus memiliki tiga nama hasil yang terisi.")
    if len({item.casefold() for item in labels}) != 3:
        raise ValueError("Nama hasil pada file konfigurasi tidak boleh sama.")
    try:
        lower, upper = float(config.get("lower_cut", 45.0)), float(config.get("upper_cut", 70.0))
        constants = [float(value) for value in config.get("sugeno_constants", [22.5, 57.5, 85.0])]
    except (TypeError, ValueError):
        raise ValueError("Batas hasil atau konstanta Sugeno bukan angka yang valid.") from None
    if not (math.isfinite(lower) and math.isfinite(upper) and 0 < lower < upper < 100):
        raise ValueError("Batas hasil pada file konfigurasi harus berurutan dan berada di antara 0 dan 100.")
    if len(constants) != 3 or not all(math.isfinite(value) for value in constants):
        raise ValueError("File konfigurasi harus memiliki tiga konstanta Sugeno yang valid.")
    if config.get("output_profile", "standard") not in {"standard", "beasiswa_reference"}:
        raise ValueError("Profil fungsi output dalam file konfigurasi tidak dikenal.")
    if config.get("rule_strategy", "equal_weight") not in {"equal_weight", "beasiswa_reference"}:
        raise ValueError("Strategi pembuatan aturan dalam file konfigurasi tidak dikenal.")
    rules = config.get("rules", [])
    if not isinstance(rules, list) or any(not isinstance(rule, dict) for rule in rules):
        raise ValueError("Daftar aturan pada file konfigurasi tidak valid.")
    return config

# ─── KONFIGURASI VARIABEL DINAMIS & ADAPTER MESIN FUZZY ─────────
# SPK mendeteksi kolom numerik dari dataset. Mesin inferensi tetap satu:
# seluruh perhitungan Mamdani, Sugeno, dan Tsukamoto dilakukan oleh evaluate_fuzzy().
BASE_BEASISWA_VARS = ["GPA", "Absences", "StudyTimeWeekly"]
BASE_DIRECTIONS = {
    "GPA": "Positif",
    "Absences": "Negatif",
    "StudyTimeWeekly": "Positif",
    "Tutoring": "Positif",
    "ParentalSupport": "Positif",
    "Extracurricular": "Positif",
    "Sports": "Positif",
    "Music": "Positif",
    "Volunteering": "Positif",
    "ParentalEducation": "Positif",
}
COLUMN_DISPLAY_NAMES = {
    "GPA": "GPA (Nilai Rata-rata)",
    "Absences": "Absensi (Hari Tidak Masuk)",
    "StudyTimeWeekly": "Waktu Belajar Mingguan",
    "Age": "Usia",
    "ParentalEducation": "Pendidikan Orang Tua",
    "Tutoring": "Bimbingan Belajar",
    "ParentalSupport": "Dukungan Orang Tua",
    "Extracurricular": "Ekstrakurikuler",
    "Sports": "Olahraga",
    "Music": "Musik",
    "Volunteering": "Kegiatan Sosial",
}
COLUMN_UNITS = {
    "GPA": "skala 0–4",
    "Absences": "hari",
    "StudyTimeWeekly": "jam per minggu",
    "Age": "tahun",
    "ParentalEducation": "tingkat",
    "Tutoring": "nilai kategori",
    "ParentalSupport": "skor dukungan",
}
CORE_OUTPUT_LABELS = ["Ditolak", "Dipertimbangkan", "Diterima"]
CORE_LOWER_CUT = 45.0
CORE_UPPER_CUT = 70.0
CORE_SUGENO_CONSTANTS = [20.16, 60.0, 88.59]
MAX_ACTIVE_RULES = MAX_RULES

# Kolom berikut tidak ditawarkan sebagai kriteria otomatis: ID, label/target,
# dan atribut demografis sensitif. Kolom lain tetap harus dinilai relevansinya.
EXCLUDED_COLUMN_NAMES = {
    "studentid", "student_id", "id", "recordid", "record_id", "index", "no",
    "gradeclass", "target", "label", "gender", "sex", "ethnicity", "race", "religion",
}


def display_variable_name(column: str) -> str:
    return COLUMN_DISPLAY_NAMES.get(column, str(column).replace("_", " ").strip().title())


def default_direction(column: str) -> str:
    if column in BASE_DIRECTIONS:
        return BASE_DIRECTIONS[column]
    key = str(column).casefold()
    negative_tokens = ("absen", "absence", "bolos", "terlambat", "late", "error", "complaint", "risiko", "risk", "utang", "debt")
    return "Negatif" if any(token in key for token in negative_tokens) else "Positif"


def detect_numeric_candidates(dataframe: pd.DataFrame) -> tuple[list[str], list[str]]:
    """Return usable numeric columns and excluded numeric columns from the dataset."""
    if dataframe is None or dataframe.empty:
        return [], []
    candidates: list[str] = []
    excluded: list[str] = []
    row_records = dataframe.to_dict(orient="records")
    for column in dataframe.columns:
        values = [ _to_float(value) for value in dataframe[column].tolist() ]
        non_missing = [value for value in dataframe[column].tolist() if not (value is None or (isinstance(value, str) and not value.strip()))]
        valid = [value for value in values if value is not None]
        ratio = len(valid) / len(non_missing) if non_missing else 0.0
        if ratio < 0.90 or len(set(valid)) < 2:
            continue
        normalized = re.sub(r"[^a-z0-9_]+", "", str(column).strip().casefold())
        probable_id = is_probable_id(str(column), row_records)
        if normalized in EXCLUDED_COLUMN_NAMES or normalized.startswith("unnamed") or probable_id:
            excluded.append(str(column))
            continue
        candidates.append(str(column))
    return candidates, excluded


def variable_domain(dataframe: pd.DataFrame, column: str) -> tuple[float, float, float, int]:
    values = [_to_float(value) for value in dataframe[column].tolist()] if dataframe is not None and column in dataframe.columns else []
    valid = sorted(value for value in values if value is not None)
    if not valid:
        if column == "GPA": return 0.0, 4.0, 2.8, 3
        if column == "Absences": return 0.0, 30.0, 10.0, 3
        if column == "StudyTimeWeekly": return 0.0, 20.0, 10.0, 3
        return 0.0, 1.0, 0.5, 3
    minimum, maximum = min(valid), max(valid)
    middle = valid[len(valid) // 2]
    unique_count = len(set(valid))
    return float(minimum), float(maximum), float(middle), unique_count


def build_dynamic_membership_configs(
    dataframe: pd.DataFrame,
    selected_vars: list[str],
    category_counts: dict[str, int],
) -> dict[str, dict[str, Any]]:
    """Use original notebook sets for the three reference variables; auto-build others."""
    reference = beasiswa_input_memberships()
    configs: dict[str, dict[str, Any]] = {}
    for variable in selected_vars:
        count = int(category_counts.get(variable, 3))
        if count not in TERM_LABELS:
            raise ValueError(f"Jumlah kategori untuk {display_variable_name(variable)} harus 2–5.")
        if variable in reference and count == 3:
            # Preserve the original membership parameters from testing.ipynb.
            configs[variable] = reference[variable]
            continue
        minimum, maximum, _, unique_count = variable_domain(dataframe, variable)
        if maximum <= minimum:
            raise ValueError(f"Kolom '{variable}' tidak memiliki rentang angka yang dapat dipakai.")
        if unique_count <= 2 and count > 2:
            raise ValueError(
                f"Kolom '{display_variable_name(variable)}' hanya memiliki dua nilai berbeda. "
                "Gunakan 2 kategori atau pilih kolom lain."
            )
        configs[variable] = {"terms": default_membership_table(minimum, maximum, count)}
    return configs


def uses_reference_beasiswa_model(
    selected_vars: list[str], mf_configs: dict[str, dict[str, Any]], directions: dict[str, str]
) -> bool:
    return (
        set(selected_vars) == set(BASE_BEASISWA_VARS)
        and len(selected_vars) == 3
        and all(len(mf_configs.get(name, {}).get("terms", [])) == 3 for name in BASE_BEASISWA_VARS)
        and directions.get("GPA", "Positif") == "Positif"
        and directions.get("Absences", "Negatif") == "Negatif"
        and directions.get("StudyTimeWeekly", "Positif") == "Positif"
    )


def build_rule_rows_for_active(
    active_vars: list[str],
    mf_configs: dict[str, dict[str, Any]],
    directions: dict[str, str],
) -> tuple[list[dict[str, str]], str, str]:
    """Return rules, output profile, and rule-generation note."""
    if not active_vars:
        raise ValueError("Pilih minimal satu variabel penilaian.")
    if uses_reference_beasiswa_model(active_vars, mf_configs, directions):
        rows = beasiswa_reference_rule_table(active_vars, mf_configs, CORE_OUTPUT_LABELS)
        return rows, "beasiswa_reference", "27 aturan acuan dari testing.ipynb digunakan tanpa perubahan."
    rows = cartesian_rule_table(
        active_vars,
        mf_configs,
        directions,
        CORE_OUTPUT_LABELS,
        lower_ratio=0.25,
        upper_ratio=0.75,
        max_rules=MAX_ACTIVE_RULES,
    )
    return rows, "standard", (
        "Aturan dibuat otomatis sebagai rekomendasi equal-weight. "
        "Tinjau dan sesuaikan aturan dengan kebijakan beasiswa sebelum hasil digunakan."
    )


class _MembershipTermView:
    def __init__(self, values):
        self.mf = np.asarray(values, dtype=float)


class _FuzzyVariableView:
    """Antarmuka visualisasi ringan berbasis definisi fungsi dari fuzzy core."""
    def __init__(self, universe, terms: dict[str, dict[str, Any]]):
        self.universe = np.asarray(universe, dtype=float)
        self._definitions = terms
        self.terms = {
            label: _MembershipTermView([membership_degree(float(x), term) for x in self.universe])
            for label, term in terms.items()
        }

    def __getitem__(self, label: str):
        return self.terms[label]

    def membership_at(self, label: str, value: float) -> float:
        return membership_degree(float(value), self._definitions[label])


def _make_input_variable_view(variable: str, config: dict[str, Any]) -> _FuzzyVariableView:
    terms = config["terms"]
    minimum = min(float(term["a"]) for term in terms)
    maximum = max(float(term.get("d", term["c"])) for term in terms)
    if maximum <= minimum:
        maximum = minimum + 1.0
    universe = np.linspace(minimum, maximum, 201)
    definitions = {str(term["label"]): term for term in terms}
    return _FuzzyVariableView(universe, definitions)


def _make_output_variable_view(output_profile: str) -> _FuzzyVariableView:
    universe = np.linspace(0, 100, 401)
    terms = {
        CORE_OUTPUT_LABELS[index]: {
            "type": "custom_output", "index": index,
        }
        for index in range(3)
    }
    # Build exact output curves through the same output_membership function used by inference.
    view = _FuzzyVariableView.__new__(_FuzzyVariableView)
    view.universe = np.asarray(universe, dtype=float)
    view._definitions = terms
    view.terms = {}
    for index, label in enumerate(CORE_OUTPUT_LABELS):
        values = [output_membership(index, float(x), CORE_LOWER_CUT, CORE_UPPER_CUT, output_profile) for x in universe]
        view.terms[label] = _MembershipTermView(values)
    return view


class CoreFuzzySimulation:
    """Small compatibility adapter: UI inputs still flow into evaluate_fuzzy()."""
    def __init__(self, method: str, active_vars: list[str], mf_configs: dict[str, dict[str, Any]],
                 rules: list[dict[str, str]], output_profile: str):
        self.method = method
        self.active_vars = list(active_vars)
        self.core_vars = list(active_vars)
        self.input: dict[str, float] = {}
        self.output: dict[str, float | None] = {}
        self.fired_rules = []
        self.mf_configs = mf_configs
        self.rules = rules
        self.output_profile = output_profile

    def compute(self):
        missing = [variable for variable in self.active_vars if variable not in self.input]
        if missing:
            raise ValueError("Input belum diisi: " + ", ".join(missing))
        results = evaluate_fuzzy(
            data=[dict(self.input)],
            selected_vars=self.core_vars,
            mf_configs=self.mf_configs,
            rules=self.rules,
            method=self.method,
            output_labels=CORE_OUTPUT_LABELS,
            lower_cut=CORE_LOWER_CUT,
            upper_cut=CORE_UPPER_CUT,
            sugeno_constants=CORE_SUGENO_CONSTANTS,
            output_profile=self.output_profile,
        )
        self.output = {"kelayakan": results[0]}
        if results[0] is None:
            raise ValueError("Nilai input kosong atau berada di luar rentang fungsi keanggotaan.")


def build_fuzzy_system(
    active_vars: list[str], method: str, mf_configs: dict[str, dict[str, Any]], directions: dict[str, str]
):
    if method not in {"Mamdani", "Sugeno", "Tsukamoto"}:
        raise ValueError("Metode fuzzy tidak dikenali.")
    rules, output_profile, rule_note = build_rule_rows_for_active(active_vars, mf_configs, directions)
    antecedents = {name: _make_input_variable_view(name, mf_configs[name]) for name in active_vars}
    simulation = CoreFuzzySimulation(method, active_vars, mf_configs, rules, output_profile)
    consequent = _make_output_variable_view(output_profile) if method == "Mamdani" else None
    return simulation, antecedents, consequent, rules, output_profile, rule_note


# ─── AKTIVITAS BONUS ───────────────────────────────────────────
ACTIVITY_BONUS_VALUES = {
    "Extracurricular": 2,
    "Sports": 2,
    "Music": 1,
    "Volunteering": 2,
}


def get_activity_bonus(extracurricular, sports, music, volunteering, selected_vars=None):
    """Bonus terpisah; aktivitas yang sudah menjadi input fuzzy tidak dihitung dua kali."""
    selected = set(selected_vars or [])
    flags = {
        "Extracurricular": extracurricular,
        "Sports": sports,
        "Music": music,
        "Volunteering": volunteering,
    }
    return sum(points for column, points in ACTIVITY_BONUS_VALUES.items()
               if column not in selected and bool(flags.get(column)))


def _activity_enabled(value: Any) -> bool:
    if value is None:
        return False
    try:
        if pd.isna(value):
            return False
        return bool(int(float(value)))
    except (TypeError, ValueError, OverflowError):
        return str(value).strip().casefold() in {"true", "yes", "ya", "1", "aktif"}


def hitung_skor_batch(df, sim: CoreFuzzySimulation, active_vars: list[str]):
    records = [{variable: row.get(variable) for variable in active_vars} for _, row in df.iterrows()]
    fuzzy_scores = evaluate_fuzzy(
        data=records,
        selected_vars=sim.core_vars,
        mf_configs=sim.mf_configs,
        rules=sim.rules,
        method=sim.method,
        output_labels=CORE_OUTPUT_LABELS,
        lower_cut=CORE_LOWER_CUT,
        upper_cut=CORE_UPPER_CUT,
        sugeno_constants=CORE_SUGENO_CONSTANTS,
        output_profile=sim.output_profile,
    )
    final_scores = []
    for (_, source), fuzzy_score in zip(df.iterrows(), fuzzy_scores):
        if fuzzy_score is None:
            final_scores.append(np.nan)
            continue
        bonus = get_activity_bonus(
            _activity_enabled(source.get("Extracurricular", 0)),
            _activity_enabled(source.get("Sports", 0)),
            _activity_enabled(source.get("Music", 0)),
            _activity_enabled(source.get("Volunteering", 0)),
            selected_vars=active_vars,
        )
        final_scores.append(min(float(fuzzy_score) + bonus, 100.0))
    return final_scores


# ─── LOAD & SIMPAN DATA ────────────────────────────────────────
CSV_PATH = Path(__file__).resolve().parent / "Student_performance_data_.csv"


def load_data():
    try:
        return pd.read_csv(CSV_PATH)
    except FileNotFoundError:
        return pd.DataFrame()
    except Exception as exc:
        st.warning(f"Dataset belum dapat dibaca: {exc}")
        return pd.DataFrame()


def simpan_ke_csv(baris: dict):
    """Append a record while preserving existing dataset columns."""
    df_existing = load_data()
    record = {column: np.nan for column in df_existing.columns}
    record.update(baris)

    if "StudentID" in df_existing.columns:
        ids = pd.to_numeric(df_existing["StudentID"], errors="coerce").dropna()
        record["StudentID"] = int(ids.max()) + 1 if not ids.empty else 9001
    elif "ID" in df_existing.columns:
        ids = pd.to_numeric(df_existing["ID"], errors="coerce").dropna()
        record["ID"] = int(ids.max()) + 1 if not ids.empty else 9001

    if "NamaSiswa" not in df_existing.columns and "NamaSiswa" in baris:
        df_existing["NamaSiswa"] = np.nan
    df_new = pd.DataFrame([record])
    df_updated = pd.concat([df_existing, df_new], ignore_index=True, sort=False)
    df_updated.to_csv(CSV_PATH, index=False)
    return record.get("StudentID", record.get("ID", len(df_updated)))


# ─── HELPER ────────────────────────────────────────────────────
def get_grade_label(gpa_val):
    if gpa_val >= 3.5: return "A", "grade-a"
    elif gpa_val >= 3.0: return "B", "grade-b"
    elif gpa_val >= 2.5: return "C", "grade-c"
    elif gpa_val >= 2.0: return "D", "grade-d"
    else: return "F", "grade-f"


def get_status(score):
    if score is None or pd.isna(score):
        return "⚪ BELUM BISA DIHITUNG", "badge-belum-dihitung"
    if score > 70:    return "✅ DITERIMA",          "badge-diterima"
    elif score >= 45: return "⚠️ DIPERTIMBANGKAN", "badge-dipertimbangkan"
    else:             return "❌ DITOLAK",            "badge-ditolak"


# ─── DATASET DAN INISIALISASI SESSION STATE ─────────────────────
source_df = load_data()
numeric_candidates, excluded_numeric_columns = detect_numeric_candidates(source_df)
if not numeric_candidates:
    # Fallback keeps the app explainable if the CSV has not been placed beside SPK.py.
    numeric_candidates = [name for name in BASE_BEASISWA_VARS]

if "active_vars" not in st.session_state:
    defaults = [name for name in BASE_BEASISWA_VARS if name in numeric_candidates]
    st.session_state.active_vars = defaults if defaults else numeric_candidates[:3]

# If the dataset changes, discard selections that no longer exist.
st.session_state.active_vars = [name for name in st.session_state.active_vars if name in numeric_candidates]
if not st.session_state.active_vars and numeric_candidates:
    st.session_state.active_vars = numeric_candidates[:min(3, len(numeric_candidates))]

if "fuzzy_method" not in st.session_state:
    st.session_state.fuzzy_method = "Mamdani"
if "rule_overrides" not in st.session_state:
    st.session_state.rule_overrides = {}
if "variable_directions" not in st.session_state:
    st.session_state.variable_directions = {name: default_direction(name) for name in numeric_candidates}
if "category_counts" not in st.session_state:
    st.session_state.category_counts = {
        name: (2 if variable_domain(source_df, name)[3] <= 2 else 3)
        for name in numeric_candidates
    }

# Keep user settings available when a new numeric column is detected.
for _column in numeric_candidates:
    st.session_state.variable_directions.setdefault(_column, default_direction(_column))
    st.session_state.category_counts.setdefault(
        _column, 2 if variable_domain(source_df, _column)[3] <= 2 else 3
    )

active_vars = list(st.session_state.active_vars)
current_category_counts = {name: int(st.session_state.category_counts.get(name, 3)) for name in active_vars}
current_directions = {name: st.session_state.variable_directions.get(name, default_direction(name)) for name in active_vars}

try:
    active_mf_configs = build_dynamic_membership_configs(source_df, active_vars, current_category_counts)
except Exception as config_error:
    active_mf_configs = {}
    st.error(f"Konfigurasi variabel belum valid: {config_error}")


# ─── SIDEBAR ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-brand-icon">🎓</div>
        <div>
            <div class="sidebar-brand-name">SPK Beasiswa</div>
            <div class="sidebar-brand-caption">Sistem Pendukung Keputusan</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 01 · Metode Penilaian")
    st.selectbox(
        "Pilih metode fuzzy",
        options=["Mamdani", "Sugeno", "Tsukamoto"],
        key="fuzzy_method",
        help="Ganti metode tanpa mengubah dataset atau variabel input."
    )
    method = st.session_state.fuzzy_method
    st.caption({
        "Mamdani": "Output fuzzy digabungkan lalu dihitung dengan centroid.",
        "Sugeno": "Setiap aturan memakai nilai konstanta sebagai output.",
        "Tsukamoto": "Setiap aturan menghasilkan nilai z dari fungsi monoton.",
    }[method])
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    st.markdown("### 02 · Identitas Siswa")
    nama = st.text_input("Nama Siswa", placeholder="Masukkan nama...")

    st.markdown("### 03 · Nilai Kriteria")
    input_values: dict[str, float] = {}
    if not active_vars:
        st.warning("Belum ada variabel tersedia. Periksa dataset CSV.")
    else:
        for variable in active_vars:
            minimum, maximum, median_value, _ = variable_domain(source_df, variable)
            if maximum <= minimum:
                maximum = minimum + 1.0
            default_value = min(max(median_value, minimum), maximum)
            range_value = maximum - minimum
            step = 1.0 if abs(range_value - round(range_value)) < 1e-9 and range_value >= 1 else max(range_value / 100.0, 0.01)
            label = display_variable_name(variable)
            unit = COLUMN_UNITS.get(variable, "sesuai dataset")
            input_key = f"input_{safe_key(variable)}"
            if input_key in st.session_state:
                try:
                    previous_value = float(st.session_state[input_key])
                    if not (minimum <= previous_value <= maximum):
                        del st.session_state[input_key]
                except (TypeError, ValueError):
                    del st.session_state[input_key]
            input_values[variable] = st.number_input(
                label,
                min_value=float(minimum),
                max_value=float(maximum),
                value=float(default_value),
                step=float(step),
                key=input_key,
                help=f"Rentang data pada dataset: {minimum:g} sampai {maximum:g} ({unit})."
            )
            if variable == "GPA":
                grade_label, grade_class = get_grade_label(input_values[variable])
                st.markdown(
                    f'<div class="info-box">Setara Grade: <span class="grade-pill {grade_class}">{grade_label}</span></div>',
                    unsafe_allow_html=True
                )

    # Bonus aktivitas tetap terpisah dari fuzzy. Jika aktivitas menjadi variabel fuzzy,
    # bonus untuk variabel tersebut otomatis tidak ditambahkan lagi.
    with st.expander("04 · Bonus Aktivitas Tambahan", expanded=False):
        activity_widgets = [
            ("Extracurricular", "Ekstrakurikuler (+2 poin)", "bonus_extracurricular"),
            ("Sports", "Olahraga (+2 poin)", "bonus_sports"),
            ("Music", "Musik (+1 poin)", "bonus_music"),
            ("Volunteering", "Volunteer / Sosial (+2 poin)", "bonus_volunteering"),
        ]
        activity_values = {}
        for column, label, widget_key in activity_widgets:
            if column in active_vars:
                activity_values[column] = False
                st.caption(f"{display_variable_name(column)} sudah menjadi variabel fuzzy; bonus terpisah dimatikan agar tidak dihitung dua kali.")
            elif column in numeric_candidates:
                activity_values[column] = st.checkbox(label, key=widget_key)
            else:
                activity_values[column] = False
        extracurricular = activity_values["Extracurricular"]
        sports = activity_values["Sports"]
        music = activity_values["Music"]
        volunteering = activity_values["Volunteering"]

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    hitung = st.button("✦  Hitung Kelayakan", use_container_width=True, type="primary")

    if "GPA" in active_vars:
        with st.expander("Panduan Grade GPA", expanded=False):
            st.markdown("""
            <div class="info-box">
            🟢 GPA ≥ 3.5 → Grade A<br>
            🔵 3.0 ≤ GPA < 3.5 → Grade B<br>
            🟡 2.5 ≤ GPA < 3.0 → Grade C<br>
            🔴 2.0 ≤ GPA < 2.5 → Grade D<br>
            ⛔ GPA < 2.0 → Grade F
            </div>
            """, unsafe_allow_html=True)


# ─── MAIN CONTENT ──────────────────────────────────────────────
method = st.session_state.fuzzy_method
method_subtitles = {
    "Mamdani": "Inferensi fuzzy dengan agregasi dan defuzzifikasi centroid",
    "Sugeno": "Inferensi fuzzy Sugeno orde-nol dengan konsekuen konstanta",
    "Tsukamoto": "Inferensi fuzzy dengan fungsi konsekuen monoton",
}
st.markdown(f"""
<div class="hero-shell">
    <div class="hero-kicker">Academic decision support system</div>
    <div class="hero-title">Sistem Kelayakan Beasiswa</div>
    <div class="hero-description">Evaluasi kelayakan berdasarkan kriteria numerik dari dataset, aktivitas, dan inferensi logika fuzzy.</div>
    <div class="hero-meta">
        <span class="hero-chip">METODE AKTIF <strong>{method}</strong></span>
        <span class="hero-chip">{method_subtitles[method]}</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Build sistem fuzzy berdasarkan variabel dan konfigurasi yang sedang dipilih.
active_vars = list(st.session_state.active_vars)
if not active_vars:
    st.error("Belum ada variabel penilaian aktif. Buka tab Pengaturan Admin untuk memilih kolom dataset.")
    st.stop()
if not active_mf_configs:
    st.error("Fungsi keanggotaan belum dapat dibuat. Periksa rentang dan tipe data kolom.")
    st.stop()

try:
    sim, antecedents, fz_kel, active_rule_rows, output_profile, active_rule_note = build_fuzzy_system(
        active_vars, method, active_mf_configs, current_directions
    )
except Exception as e:
    st.error(f"Gagal membangun sistem fuzzy: {e}")
    st.stop()

tab1, tab2, tab3, tab4, tab_admin = st.tabs([
    "Evaluasi Siswa", "Visualisasi Fuzzy", "Data Statistik", "Data Asli", "⚙️ Pengaturan Admin"
])


# ══════════════════════════════════════════════════════════════
# TAB ADMIN — PENGATURAN KATEGORI & RULE
# ══════════════════════════════════════════════════════════════

with tab_admin:
    st.markdown("### ⚙️ Pengaturan Admin")
    st.markdown(
        '<div class="admin-box">Pilih kolom angka dari dataset sebagai kriteria penilaian. '
        'SPK akan membuat fungsi keanggotaan dan aturan awal secara otomatis. Arah dan aturan tetap perlu ditinjau sebelum digunakan.</div>',
        unsafe_allow_html=True
    )
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown("### 1️⃣ Pilih Variabel yang Digunakan")

    if source_df.empty:
        st.warning("Dataset belum ditemukan. Letakkan Student_performance_data_.csv di folder yang sama dengan SPK.py.")
        selected_ui_vars = []
    else:
        selected_ui_vars = st.multiselect(
            "Kolom angka yang ingin dijadikan kriteria",
            options=numeric_candidates,
            default=[name for name in active_vars if name in numeric_candidates],
            format_func=display_variable_name,
            help="Bisa memilih lebih dari tiga kolom. Kolom ID, label target, dan atribut demografis sensitif tidak ditawarkan sebagai kriteria."
        )
        st.caption(f"{len(numeric_candidates)} kolom angka yang dapat dipilih terdeteksi dari dataset.")

    if excluded_numeric_columns:
        with st.expander("Kolom angka yang tidak ditawarkan", expanded=False):
            st.write(", ".join(excluded_numeric_columns))
            st.caption("Kolom tersebut terdeteksi sebagai ID, label/target, atau atribut demografis sensitif. Tinjau kebijakan dan tujuan penelitian sebelum menggunakannya sebagai kriteria.")

    preview_directions: dict[str, str] = {}
    preview_category_counts: dict[str, int] = {}
    if selected_ui_vars:
        st.markdown("### 2️⃣ Atur Arah dan Jumlah Kategori")
        st.caption("Arah Positif berarti nilai yang lebih tinggi dianggap lebih baik. Arah Negatif berarti nilai yang lebih rendah dianggap lebih baik.")
        for offset in range(0, len(selected_ui_vars), 3):
            config_cols = st.columns(3)
            for col, variable in zip(config_cols, selected_ui_vars[offset:offset + 3]):
                with col:
                    minimum, maximum, _, unique_count = variable_domain(source_df, variable)
                    st.markdown(f"**{display_variable_name(variable)}**")
                    st.caption(f"Rentang data: {minimum:g} – {maximum:g} · {unique_count} nilai berbeda")
                    direction_options = ["Positif", "Negatif"]
                    direction_default = st.session_state.variable_directions.get(variable, default_direction(variable))
                    preview_directions[variable] = st.selectbox(
                        "Arah penilaian",
                        direction_options,
                        index=direction_options.index(direction_default),
                        key=f"admin_direction_{safe_key(variable)}"
                    )
                    category_options = [2, 3, 4, 5]
                    category_default = int(st.session_state.category_counts.get(variable, 3))
                    preview_category_counts[variable] = st.selectbox(
                        "Jumlah kategori fuzzy",
                        category_options,
                        index=category_options.index(category_default) if category_default in category_options else 1,
                        key=f"admin_categories_{safe_key(variable)}"
                    )
                    if unique_count <= 2 and preview_category_counts[variable] > 2:
                        st.warning("Kolom ini hanya punya dua nilai berbeda. Gunakan 2 kategori.")

        try:
            preview_configs = build_dynamic_membership_configs(source_df, selected_ui_vars, preview_category_counts)
            preview_rule_rows, preview_profile, preview_note = build_rule_rows_for_active(
                selected_ui_vars, preview_configs, preview_directions
            )
            preview_rule_count = len(preview_rule_rows)
        except Exception as preview_error:
            preview_configs, preview_rule_rows, preview_profile = {}, [], "standard"
            preview_note = str(preview_error)
            preview_rule_count = 0
            st.error(f"Konfigurasi belum bisa dibuat: {preview_error}")
    else:
        preview_configs, preview_rule_rows, preview_profile = {}, [], "standard"
        preview_note = "Pilih minimal satu variabel untuk membuat aturan."
        preview_rule_count = 0
        st.info("Pilih minimal satu kolom angka untuk melanjutkan.")

    col_apply, col_reset = st.columns(2)
    with col_apply:
        apply_disabled = not selected_ui_vars or preview_rule_count == 0
        if st.button("✅ Terapkan Konfigurasi", type="primary", use_container_width=True, disabled=apply_disabled):
            st.session_state.active_vars = list(selected_ui_vars)
            st.session_state.variable_directions.update(preview_directions)
            st.session_state.category_counts.update(preview_category_counts)
            st.session_state.rule_overrides = {}
            st.success("Konfigurasi berhasil diterapkan.")
            st.rerun()
    with col_reset:
        reset_vars = [name for name in BASE_BEASISWA_VARS if name in numeric_candidates]
        if not reset_vars:
            reset_vars = numeric_candidates[:min(3, len(numeric_candidates))]
        if st.button("🔄 Reset ke Default", use_container_width=True):
            st.session_state.active_vars = reset_vars
            for name in reset_vars:
                st.session_state.variable_directions[name] = default_direction(name)
                st.session_state.category_counts[name] = 3 if variable_domain(source_df, name)[3] > 2 else 2
            st.session_state.rule_overrides = {}
            st.rerun()

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown("### 3️⃣ Pratinjau Fungsi Keanggotaan")
    if preview_configs:
        mf_preview_rows = []
        for variable in selected_ui_vars:
            for term in preview_configs[variable]["terms"]:
                mf_preview_rows.append({
                    "Variabel": display_variable_name(variable),
                    "Kategori": term["label"],
                    "Bentuk": "Trapesium" if term.get("type") == "trapmf" else "Segitiga",
                    "a": term["a"], "b": term["b"], "c": term["c"],
                    "d": term.get("d", "—"),
                })
        st.dataframe(pd.DataFrame(mf_preview_rows), use_container_width=True, hide_index=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown("### 4️⃣ Tabel Rule Aktif")
    if preview_rule_rows:
        total_rules = len(preview_rule_rows)
        n_diterima = sum(1 for row in preview_rule_rows if row["Keputusan"] == CORE_OUTPUT_LABELS[2])
        n_dipertimb = sum(1 for row in preview_rule_rows if row["Keputusan"] == CORE_OUTPUT_LABELS[1])
        n_ditolak = sum(1 for row in preview_rule_rows if row["Keputusan"] == CORE_OUTPUT_LABELS[0])
        col_r1, col_r2, col_r3, col_r4 = st.columns(4, gap="large")
        with col_r1:
            st.markdown(f'<div class="metric-card rule-summary-card"><h4>Total Rule</h4><h2>{total_rules}</h2></div>', unsafe_allow_html=True)
        with col_r2:
            st.markdown(f'<div class="metric-card rule-summary-card"><h4>Diterima</h4><h2>{n_diterima}</h2></div>', unsafe_allow_html=True)
        with col_r3:
            st.markdown(f'<div class="metric-card rule-summary-card"><h4>Dipertimbangkan</h4><h2>{n_dipertimb}</h2></div>', unsafe_allow_html=True)
        with col_r4:
            st.markdown(f'<div class="metric-card rule-summary-card"><h4>Ditolak</h4><h2>{n_ditolak}</h2></div>', unsafe_allow_html=True)
        st.markdown('<div class="rule-table-gap"></div>', unsafe_allow_html=True)
        st.markdown("#### Rincian aturan")
        st.markdown('<div class="rule-table-subtitle">Daftar kombinasi kategori dan keputusan yang akan dipakai saat evaluasi.</div>', unsafe_allow_html=True)
        st.dataframe(
            pd.DataFrame(preview_rule_rows),
            use_container_width=True,
            hide_index=True,
            height=min(420, 38 * min(total_rules, 10) + 70),
        )
        st.markdown('<div class="rule-table-bottom-gap"></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="info-box">{preview_note}</div>', unsafe_allow_html=True)
        if total_rules > MAX_ACTIVE_RULES:
            st.warning(f"Jumlah aturan {total_rules:,} melebihi batas aplikasi {MAX_ACTIVE_RULES:,}. Kurangi variabel atau kategori.")
    else:
        st.info(preview_note)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown("### 5️⃣ Konfigurasi Saat Ini")
    if active_vars:
        active_display = " + ".join(display_variable_name(name) for name in active_vars)
        category_product = " × ".join(str(len(active_mf_configs[name]["terms"])) for name in active_vars)
        current_rule_count = math.prod(len(active_mf_configs[name]["terms"]) for name in active_vars)
        st.markdown(
            f'<div class="info-box">Variabel aktif: <strong>{active_display}</strong><br>'
            f'Jumlah rule: <strong>{current_rule_count:,}</strong><br>'
            f'Kombinasi kategori: <strong>{category_product} = {current_rule_count:,}</strong></div>',
            unsafe_allow_html=True
        )


# ══════════════════════════════════════════════════════════════
# TAB 1: EVALUASI
# ══════════════════════════════════════════════════════════════

with tab1:
    score = None
    score_fuzzy = None
    bonus = 0
    status_text = "⚪ BELUM DIHITUNG"
    status_class = "badge-belum-dihitung"

    if not hitung:
        st.markdown("""
        <div class="info-box" style="text-align:center; padding: 40px 20px; font-size:1.05rem;">
            📋 Isi nilai kriteria di sidebar, lalu klik <strong>Hitung Kelayakan</strong> untuk melihat hasil evaluasi.
        </div>
        """, unsafe_allow_html=True)
        active_text = ", ".join(display_variable_name(name) for name in active_vars)
        st.markdown(
            f'<div class="info-box">Variabel yang sedang digunakan: <strong>{active_text}</strong>. '
            f'Kamu bisa menambah atau mengganti kolom di tab <strong>Pengaturan Admin</strong>.</div>',
            unsafe_allow_html=True
        )
    else:
        try:
            sim.input.update(input_values)
            sim.compute()
            score_fuzzy = sim.output["kelayakan"]
            bonus = get_activity_bonus(extracurricular, sports, music, volunteering, selected_vars=active_vars)
            score = min(float(score_fuzzy) + bonus, 100.0)
            status_text, status_class = get_status(score)
        except Exception as exc:
            st.error(f"Tidak dapat menghitung kelayakan: {exc}")

        if score is not None and nama.strip():
            try:
                save_data = {"NamaSiswa": nama, **input_values}
                activity_flags = {
                    "Extracurricular": extracurricular,
                    "Sports": sports,
                    "Music": music,
                    "Volunteering": volunteering,
                }
                for activity_column, activity_value in activity_flags.items():
                    # Jangan menimpa nilai input fuzzy jika kolom aktivitas dipilih sebagai kriteria.
                    if activity_column not in active_vars:
                        save_data[activity_column] = int(bool(activity_value))
                new_id = simpan_ke_csv(save_data)
                st.success(f"✅ Data **{nama}** berhasil disimpan (ID: {new_id}).")
            except Exception as exc:
                st.warning(f"Hasil berhasil dihitung, tetapi data belum tersimpan: {exc}")
        elif score is not None and not nama.strip():
            st.warning("Hasil sudah dihitung. Isi nama siswa bila ingin menyimpan data ini ke CSV.")

        if score is not None:
            col1, col2, col3 = st.columns([1, 1, 1])
            with col1:
                st.markdown("#### Identitas dan Kriteria")
                st.markdown(f"**Nama:** {nama if nama else 'Belum diisi'}")
                for variable in active_vars:
                    value = input_values[variable]
                    st.markdown(f"**{display_variable_name(variable)}:** `{value:g}`")
                activities = []
                if extracurricular and "Extracurricular" not in active_vars: activities.append("Ekskul")
                if sports and "Sports" not in active_vars: activities.append("Olahraga")
                if music and "Music" not in active_vars: activities.append("Musik")
                if volunteering and "Volunteering" not in active_vars: activities.append("Volunteer")
                st.markdown(f"**Bonus aktivitas:** {', '.join(activities) if activities else 'Tidak ada'}")

            with col2:
                st.markdown("#### Skor Kelayakan")
                st.markdown(f'<div class="score-big">{score:.1f}</div>', unsafe_allow_html=True)
                st.caption(f"Skor fuzzy: {score_fuzzy:.1f} | Bonus terpisah: +{bonus}")
                st.markdown('<div style="color:#8299b5; font-size:0.9rem;">dari 100</div>', unsafe_allow_html=True)
                fig_gauge = go.Figure(go.Indicator(
                    mode="gauge+number", value=score, domain={"x": [0, 1], "y": [0, 1]},
                    gauge={
                        "axis": {"range": [0, 100], "tickcolor": "#4facfe"},
                        "bar": {"color": "#4facfe"}, "bgcolor": "#0d1b2a",
                        "steps": [
                            {"range": [0, CORE_LOWER_CUT], "color": "rgba(203,45,62,0.2)"},
                            {"range": [CORE_LOWER_CUT, CORE_UPPER_CUT], "color": "rgba(247,151,30,0.2)"},
                            {"range": [CORE_UPPER_CUT, 100], "color": "rgba(0,176,155,0.2)"},
                        ],
                        "threshold": {"line": {"color": "white", "width": 2}, "thickness": 0.75, "value": score},
                    },
                    number={"font": {"color": "#4facfe", "size": 40}},
                ))
                fig_gauge.update_layout(height=200, margin=dict(l=20, r=20, t=20, b=20), paper_bgcolor="rgba(0,0,0,0)", font={"color": "#a8d4f5"})
                st.plotly_chart(fig_gauge, use_container_width=True)

            with col3:
                st.markdown("#### Status")
                st.markdown(f'<div class="{status_class}">{status_text}</div>', unsafe_allow_html=True)
                if score > CORE_UPPER_CUT:
                    st.markdown('<div class="info-box">Siswa memenuhi batas penilaian model. Keputusan tetap perlu mengikuti verifikasi administrasi beasiswa.</div>', unsafe_allow_html=True)
                elif score >= CORE_LOWER_CUT:
                    st.markdown('<div class="info-box">Siswa berada pada kategori pertimbangan. Periksa kembali dokumen dan kriteria pendukung.</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="info-box">Skor belum mencapai batas minimum model. Tinjau kembali data dan kriteria yang digunakan.</div>', unsafe_allow_html=True)

            st.markdown("### Derajat Keanggotaan Fuzzy")
            for offset in range(0, len(active_vars), 3):
                mf_cols = st.columns(min(3, len(active_vars) - offset))
                for col, variable in zip(mf_cols, active_vars[offset:offset + 3]):
                    with col:
                        st.markdown(f"**{display_variable_name(variable)}**")
                        for label in antecedents[variable].terms:
                            degree = antecedents[variable].membership_at(label, input_values[variable])
                            color = "#4facfe" if degree > 0 else "#3d5a80"
                            st.markdown(f'<div style="color:{color}">• {label}: <strong>{degree:.3f}</strong></div>', unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown(f"### 📋 Rule Basis Fuzzy {method} (Aktif)")
    rule_display = []
    for index, rule in enumerate(active_rule_rows, start=1):
        display_row = {"No": index}
        for variable in active_vars:
            display_row[display_variable_name(variable)] = rule[variable]
        display_row["Keputusan"] = rule["Keputusan"]
        rule_display.append(display_row)
    df_rules_active = pd.DataFrame(rule_display)
    st.markdown('<div class="rule-table-gap"></div>', unsafe_allow_html=True)
    st.markdown("#### Rincian basis aturan")
    st.markdown('<div class="rule-table-subtitle">Aturan berikut menjadi dasar perhitungan untuk metode yang sedang dipilih.</div>', unsafe_allow_html=True)
    st.dataframe(
        df_rules_active,
        use_container_width=True,
        hide_index=True,
        height=min(430, 38 * min(len(df_rules_active), 10) + 70),
    )
    st.markdown('<div class="rule-table-bottom-gap"></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="info-box">{active_rule_note}</div>', unsafe_allow_html=True)

    col_leg1, col_leg2, col_leg3 = st.columns(3)
    with col_leg1:
        st.markdown('<div class="info-box" style="border-left-color:#00b09b; background:rgba(0,176,155,0.08);">🟢 <strong>Diterima</strong> — Skor > 70</div>', unsafe_allow_html=True)
    with col_leg2:
        st.markdown('<div class="info-box" style="border-left-color:#f7971e; background:rgba(247,151,30,0.08);">🟡 <strong>Dipertimbangkan</strong> — 45 ≤ Skor ≤ 70</div>', unsafe_allow_html=True)
    with col_leg3:
        st.markdown('<div class="info-box" style="border-left-color:#ef473a; background:rgba(203,45,62,0.08);">🔴 <strong>Ditolak</strong> — Skor < 45</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# TAB 2: VISUALISASI FUZZY
# ══════════════════════════════════════════════════════════════

with tab2:
    st.markdown("### Fungsi Keanggotaan dan Output Metode")
    method_notes = {
        "Mamdani": "Setiap rule menghasilkan himpunan fuzzy. Hasil semua rule digabungkan, kemudian diubah menjadi satu skor tegas menggunakan metode centroid.",
        "Sugeno": "Setiap rule menghasilkan konstanta: Ditolak = 20,16; Dipertimbangkan = 60,00; dan Diterima = 88,59. Konstanta preset model beasiswa adalah 20,16; 60,00; dan 88,59. Nilai ini merupakan parameter model yang dapat ditinjau, bukan parameter universal metode Sugeno. Skor akhir adalah rata-rata terbobot berdasarkan kekuatan aktivasi rule.",
        "Tsukamoto": "Setiap rule menghasilkan nilai z dari fungsi konsekuen yang monoton. Skor akhir adalah rata-rata terbobot seluruh nilai z berdasarkan kekuatan aktivasi rule.",
    }
    st.markdown(f'<div class="info-box">{method_notes[method]}</div>', unsafe_allow_html=True)

    def plot_mf(universe, variable, input_val, title, xlabel):
        fig         = go.Figure()
        colors      = ['#4facfe', '#00f2fe', '#a8d4f5']
        fill_colors = ['rgba(79,172,254,0.15)', 'rgba(0,242,254,0.15)', 'rgba(168,212,245,0.15)']
        for i, label in enumerate(variable.terms.keys()):
            fig.add_trace(go.Scatter(
                x=universe, y=variable[label].mf,
                mode='lines',
                name=label.capitalize(),
                line=dict(color=colors[i % len(colors)], width=2.5),
                fill='tozeroy',
                fillcolor=fill_colors[i % len(fill_colors)]
            ))
        fig.add_vline(
            x=input_val, line_dash="dash",
            line_color="#ffd200", line_width=2,
            annotation_text=f"  {input_val}",
            annotation_font_color="#ffd200"
        )
        fig.update_layout(
            title=dict(text=title, font=dict(color='#a8d4f5', size=14)),
            xaxis=dict(title=xlabel, color='#a8d4f5', gridcolor='#1e3a5f'),
            yaxis=dict(title='Derajat Keanggotaan', range=[0, 1.1], color='#a8d4f5', gridcolor='#1e3a5f'),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(13,27,42,0.8)',
            legend=dict(font=dict(color='#a8d4f5'), bgcolor='rgba(0,0,0,0)'),
            height=280,
            margin=dict(l=10, r=10, t=40, b=30)
        )
        return fig

    # Tampilkan fungsi keanggotaan untuk semua variabel yang dipilih.
    active_mfs = [
        (antecedents[variable], input_values.get(variable, variable_domain(source_df, variable)[2]),
         display_variable_name(variable), COLUMN_UNITS.get(variable, "Nilai"))
        for variable in active_vars
    ]
    for i in range(0, len(active_mfs), 2):
        cols = st.columns(2)
        for j, (ant, val, title, xlabel) in enumerate(active_mfs[i:i + 2]):
            with cols[j]:
                st.plotly_chart(plot_mf(ant.universe, ant, val, title, xlabel), use_container_width=True)

    # Visualisasi output mengikuti mekanisme metode yang dipilih.
    def plot_method_output(selected_method, current_score):
        fig = go.Figure()
        x = np.arange(0, 101, 1)

        if selected_method == 'Sugeno':
            singleton_values = dict(zip(CORE_OUTPUT_LABELS, CORE_SUGENO_CONSTANTS))
            palette = {'Ditolak': '#ef473a', 'Dipertimbangkan': '#ffd200', 'Diterima': '#00b09b'}
            for label, value in singleton_values.items():
                fig.add_trace(go.Scatter(
                    x=[value, value], y=[0, 1], mode='lines+markers+text',
                    name=f'{label} ({value:g})',
                    line=dict(color=palette[label], width=3, dash='dash'),
                    marker=dict(size=9), text=['', label], textposition='top center'
                ))
            fig.add_trace(go.Scatter(
                x=[current_score], y=[0.12], mode='markers+text',
                name=f'Skor saat ini ({current_score:.1f})',
                marker=dict(color='white', size=13, symbol='diamond'),
                text=[f'{current_score:.1f}'], textposition='bottom center'
            ))
            y_title = 'Nilai singleton (konstanta)'
            y_range = [-0.05, 1.35]
        else:
            # Ketiga konsekuen Tsukamoto bersifat monoton.
            output_memberships = {
                'Ditolak (menurun)': np.array([tsukamoto_consequent_membership(0, float(v), CORE_LOWER_CUT, CORE_UPPER_CUT) for v in x]),
                'Dipertimbangkan (menaik)': np.array([tsukamoto_consequent_membership(1, float(v), CORE_LOWER_CUT, CORE_UPPER_CUT) for v in x]),
                'Diterima (menaik)': np.array([tsukamoto_consequent_membership(2, float(v), CORE_LOWER_CUT, CORE_UPPER_CUT) for v in x]),
            }
            palette = ['#ef473a', '#ffd200', '#00b09b']
            for (label, membership), color in zip(output_memberships.items(), palette):
                fig.add_trace(go.Scatter(
                    x=x, y=membership, mode='lines', name=label,
                    line=dict(color=color, width=2.5), fill='tozeroy',
                    fillcolor={'#ef473a': 'rgba(239,71,58,0.10)', '#ffd200': 'rgba(255,210,0,0.10)', '#00b09b': 'rgba(0,176,155,0.10)'}[color]
                ))
            fig.add_vline(
                x=current_score, line_dash='dash', line_color='white', line_width=2,
                annotation_text=f'Skor {current_score:.1f}',
                annotation_font_color='white'
            )
            y_title = 'Derajat Keanggotaan'
            y_range = [0, 1.1]

        fig.update_layout(
            title=dict(text=f'Output Kelayakan — {selected_method}', font=dict(color='#a8d4f5', size=14)),
            xaxis=dict(title='Skor Kelayakan', range=[0, 100], color='#a8d4f5', gridcolor='#1e3a5f'),
            yaxis=dict(title=y_title, range=y_range, color='#a8d4f5', gridcolor='#1e3a5f'),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(13,27,42,0.8)',
            legend=dict(font=dict(color='#a8d4f5'), bgcolor='rgba(0,0,0,0)'),
            height=300, margin=dict(l=12, r=12, t=45, b=35),
            hovermode='x unified'
        )
        return fig

    score_for_visualization = float(score) if score is not None else 0.0
    if method == 'Mamdani' and fz_kel is not None:
        output_fig = plot_mf(fz_kel.universe, fz_kel, score_for_visualization, 'Output Kelayakan — Mamdani', 'Skor')
    else:
        output_fig = plot_method_output(method, score_for_visualization)
    st.plotly_chart(output_fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════
# TAB 3: STATISTIK DATA
# ══════════════════════════════════════════════════════════════

with tab3:
    df = load_data()
    if df.empty:
        st.warning("File Student_performance_data_.csv tidak ditemukan atau belum berisi data.")
    else:
        st.markdown("### Ringkasan Dataset")
        metrics = [
            ("Total Data", f"{len(df):,}"),
            ("Total Kolom", f"{len(df.columns)}"),
            ("Kriteria Aktif", f"{len(active_vars)}"),
            ("Rule Aktif", f"{len(active_rule_rows):,}"),
        ]
        metric_cols = st.columns(4)
        for col, (label, value) in zip(metric_cols, metrics):
            with col:
                st.markdown(f'<div class="metric-card"><h4>{label}</h4><h2>{value}</h2></div>', unsafe_allow_html=True)

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        df_rank = df.copy()
        with st.spinner("Menghitung skor kelayakan seluruh siswa..."):
            df_rank["Skor_Kelayakan"] = hitung_skor_batch(df_rank, sim, active_vars)
        df_rank["Status"] = [
            "Belum bisa dihitung" if pd.isna(value) else "Ditolak" if value < CORE_LOWER_CUT
            else "Dipertimbangkan" if value <= CORE_UPPER_CUT else "Diterima"
            for value in df_rank["Skor_Kelayakan"]
        ]

        col_left, col_right = st.columns(2)
        with col_left:
            status_counts = df_rank["Status"].value_counts()
            fig_pie = go.Figure(go.Pie(
                labels=status_counts.index, values=status_counts.values, hole=0.4,
                marker=dict(colors=[
                    "#cb2d3e" if label == "Ditolak" else "#f7971e" if label == "Dipertimbangkan"
                    else "#00b09b" if label == "Diterima" else "#64748b"
                    for label in status_counts.index
                ]), textfont=dict(color="white")
            ))
            fig_pie.update_layout(
                title=dict(text="Distribusi Keputusan", font=dict(color="#a8d4f5")),
                paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#a8d4f5"), height=320
            )
            st.plotly_chart(fig_pie, use_container_width=True)

        with col_right:
            if active_vars:
                chart_var = active_vars[0]
                chart_values = pd.to_numeric(df[chart_var], errors="coerce").dropna()
                if not chart_values.empty:
                    fig_hist = px.histogram(
                        x=chart_values, nbins=30, color_discrete_sequence=["#4facfe"],
                        title=f"Distribusi {display_variable_name(chart_var)}"
                    )
                    fig_hist.update_layout(
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(13,27,42,0.8)",
                        font=dict(color="#a8d4f5"), xaxis=dict(gridcolor="#1e3a5f"),
                        yaxis=dict(gridcolor="#1e3a5f"), height=320
                    )
                    st.plotly_chart(fig_hist, use_container_width=True)
                else:
                    st.info(f"Belum ada nilai numerik untuk {display_variable_name(chart_var)}.")

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        st.markdown("### Ranking Berdasarkan Skor Kelayakan")
        activity_cols = {"Extracurricular": "Ekskul", "Sports": "Olahraga", "Music": "Musik", "Volunteering": "Volunteer"}
        available_act = {key: label for key, label in activity_cols.items() if key in df_rank.columns}
        df_rank["Kegiatan"] = df_rank.apply(
            lambda row: ", ".join(label for key, label in available_act.items() if _activity_enabled(row.get(key))) or "—",
            axis=1,
        )
        ranking_df = df_rank.sort_values("Skor_Kelayakan", ascending=False, na_position="last").reset_index(drop=True)
        ranking_df.insert(0, "Ranking", ranking_df.index + 1)

        col_search, col_filter = st.columns([2, 1])
        with col_search:
            search_id = st.text_input("🔍 Cari ID Siswa", placeholder="Ketik StudentID...")
        with col_filter:
            filter_status = st.selectbox("Filter Status", ["Semua", "Diterima", "Dipertimbangkan", "Ditolak", "Belum bisa dihitung"])
        display_df = ranking_df.copy()
        id_col = "StudentID" if "StudentID" in display_df.columns else ("ID" if "ID" in display_df.columns else display_df.columns[0])
        if search_id:
            display_df = display_df[display_df[id_col].astype(str).str.contains(search_id, case=False, na=False)]
        if filter_status != "Semua":
            display_df = display_df[display_df["Status"] == filter_status]

        show_cols = ["Ranking", id_col] + [name for name in active_vars if name in display_df.columns] + ["Kegiatan", "Skor_Kelayakan", "Status"]
        show_cols = list(dict.fromkeys(column for column in show_cols if column in display_df.columns))
        table_df = display_df[show_cols].rename(columns={
            id_col: "ID Siswa", "Skor_Kelayakan": "Skor Kelayakan",
            **{name: display_variable_name(name) for name in active_vars},
        })

        def highlight_status(row):
            status = row["Status"]
            if status == "Diterima": bg = "background-color: rgba(0,176,155,0.15); color: #00b09b"
            elif status == "Dipertimbangkan": bg = "background-color: rgba(247,151,30,0.15); color: #f7971e"
            elif status == "Ditolak": bg = "background-color: rgba(203,45,62,0.15); color: #ef473a"
            else: bg = "background-color: rgba(148,163,184,0.12); color: #cbd5e1"
            return [bg] * len(row)

        formatter = {"Skor Kelayakan": "{:.2f}"}
        for variable in active_vars:
            if variable in df_rank.columns:
                try:
                    if pd.api.types.is_float_dtype(df_rank[variable]):
                        formatter[display_variable_name(variable)] = "{:.3f}"
                except Exception:
                    pass
        st.dataframe(
            table_df.style.apply(highlight_status, axis=1).format(formatter),
            use_container_width=True, height=450
        )
        st.caption(f"Menampilkan {len(display_df):,} dari {len(ranking_df):,} siswa")


# ══════════════════════════════════════════════════════════════
# TAB 4: DATA ASLI
# ══════════════════════════════════════════════════════════════

with tab4:
    st.markdown("### Data Asli Dataset")

    df_raw = load_data()

    if df_raw.empty:
        st.warning("File `Student_performance_data_.csv` tidak ditemukan.")
    else:
        col_i1, col_i2, col_i3 = st.columns(3)
        with col_i1:
            st.markdown(f'<div class="metric-card"><h4 style="color:#a8d4f5;">Total Baris</h4><h2 style="color:#4facfe;">{len(df_raw):,}</h2></div>', unsafe_allow_html=True)
        with col_i2:
            st.markdown(f'<div class="metric-card"><h4 style="color:#a8d4f5;">Total Kolom</h4><h2 style="color:#4facfe;">{len(df_raw.columns)}</h2></div>', unsafe_allow_html=True)
        with col_i3:
            missing = df_raw.isnull().sum().sum()
            st.markdown(f'<div class="metric-card"><h4 style="color:#a8d4f5;">Missing Values</h4><h2 style="color:#4facfe;">{missing}</h2></div>', unsafe_allow_html=True)

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

        col_search2, col_col, col_rows = st.columns([2, 2, 1])
        with col_search2:
            search_raw = st.text_input("🔍 Cari nilai...", placeholder="Ketik untuk mencari di semua kolom...", key="search_raw")
        with col_col:
            all_cols   = ["Semua Kolom"] + list(df_raw.columns)
            filter_col = st.selectbox("Tampilkan Kolom", all_cols, key="filter_col_raw")
        with col_rows:
            n_rows = st.selectbox("Baris per halaman", [25, 50, 100, 200], key="n_rows_raw")

        df_display = df_raw.copy()
        if search_raw:
            mask = df_display.astype(str).apply(lambda col: col.str.contains(search_raw, case=False, na=False)).any(axis=1)
            df_display = df_display[mask]
        if filter_col != "Semua Kolom":
            df_display = df_display[[filter_col]]

        st.markdown(f"Menampilkan **{min(n_rows, len(df_display)):,}** dari **{len(df_display):,}** baris")
        st.dataframe(df_display.head(n_rows), use_container_width=True, height=400)

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        st.markdown("### 🗑️ Hapus Data Siswa")

        id_col_raw = 'StudentID' if 'StudentID' in df_raw.columns else df_raw.columns[0]
        all_ids    = df_raw[id_col_raw].astype(str).tolist()

        col_del1, col_del2 = st.columns([3, 1])
        with col_del1:
            hapus_id_input = st.text_input(
                f"Masukkan {id_col_raw} yang ingin dihapus",
                placeholder=f"Contoh: {all_ids[0] if all_ids else '1001'}",
                key="hapus_id_input"
            )

        if hapus_id_input:
            preview = df_raw[df_raw[id_col_raw].astype(str) == hapus_id_input.strip()]
            if preview.empty:
                st.warning(f"StudentID **{hapus_id_input}** tidak ditemukan di dataset.")
            else:
                st.markdown("**Preview data yang akan dihapus:**")
                st.dataframe(preview, use_container_width=True)
                konfirmasi = st.checkbox(
                    f"✅ Saya yakin ingin menghapus data StudentID **{hapus_id_input}**",
                    key="konfirmasi_hapus"
                )
                if konfirmasi:
                    col_btn1, col_btn2 = st.columns([1, 3])
                    with col_btn1:
                        hapus_btn = st.button("🗑️ Hapus Sekarang", type="primary", use_container_width=True)
                    if hapus_btn:
                        try:
                            df_after = df_raw[df_raw[id_col_raw].astype(str) != hapus_id_input.strip()]
                            df_after.to_csv(CSV_PATH, index=False)
                            st.success(f"✅ Data StudentID **{hapus_id_input}** berhasil dihapus!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Gagal menghapus data: {e}")

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        with st.expander("📊 Statistik Deskriptif"):
            st.dataframe(df_raw.describe().T.style.format("{:.3f}"), use_container_width=True)

        csv_bytes = df_raw.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="⬇️ Download Dataset (CSV)",
            data=csv_bytes,
            file_name="Student_performance_data_.csv",
            mime="text/csv",
            use_container_width=True,
        )


# ─── FOOTER ────────────────────────────────────────────────────
st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
st.markdown(
    f'<div class="footer">SPK Beasiswa • Metode Fuzzy {method} </div>',
    unsafe_allow_html=True
)