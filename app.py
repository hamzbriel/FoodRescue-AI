"""
FoodRescue AI — Food Waste Intelligence Dashboard
Aplikasi Streamlit untuk analisis dan visualisasi food waste.
"""

import os
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from agent import (
    QUESTIONS,
    answer_question,
    analyze_top_foods,
    generate_recommendations,
    get_summary_stats,
)

# ---------------------------------------------------------------------------
# Konfigurasi halaman
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="FoodRescue AI",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Palet warna
# ---------------------------------------------------------------------------
COLOR_PRIMARY = "#2E7D32"       # hijau tua
COLOR_SECONDARY = "#66BB6A"     # hijau muda
COLOR_ACCENT = "#A5D6A7"        # hijau sangat muda
COLOR_GRAY = "#757575"
COLOR_LIGHT_GRAY = "#F5F5F5"
COLOR_WARNING = "#FF8F00"
COLOR_DANGER = "#C62828"

PLOTLY_COLORS = [
    COLOR_PRIMARY, COLOR_SECONDARY, "#81C784", "#AED581",
    "#DCE775", "#FFF176", "#FFD54F", "#FFAB40",
]

# ---------------------------------------------------------------------------
# CSS kustom
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    /* ================================================================== */
    /* LIGHT MODE (default)                                                 */
    /* ================================================================== */

    /* Section header */
    .section-header {
        font-size: 1.05rem;
        font-weight: 700;
        color: #1B5E20;
        border-bottom: 2px solid #A5D6A7;
        padding-bottom: 6px;
        margin-bottom: 12px;
        margin-top: 8px;
    }

    /* KPI card */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E8F5E9;
        border-left: 4px solid #2E7D32;
        border-radius: 8px;
        padding: 16px 20px;
        margin: 4px 0;
    }
    .kpi-label {
        font-size: 0.78rem;
        color: #616161;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 4px;
    }
    .kpi-value {
        font-size: 1.7rem;
        font-weight: 700;
        color: #1B5E20;
        line-height: 1.2;
    }
    .kpi-sub {
        font-size: 0.75rem;
        color: #757575;
        margin-top: 4px;
    }

    /* Insight card */
    .insight-header {
        background: #F1F8E9;
        border: 1px solid #C5E1A5;
        border-left: 4px solid #2E7D32;
        border-radius: 8px 8px 0 0;
        padding: 10px 18px;
        font-weight: 700;
        font-size: 0.95rem;
        color: #1B5E20;
    }
    .insight-body {
        background: #FFFFFF;
        border: 1px solid #E8F5E9;
        border-top: none;
        border-radius: 0 0 8px 8px;
        padding: 0;
        margin-bottom: 14px;
    }
    .insight-section {
        padding: 10px 18px;
        border-bottom: 1px solid #F0F0F0;
    }
    .insight-section:last-child { border-bottom: none; }
    .insight-label {
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 4px;
    }
    .label-temuan   { color: #1565C0; }
    .label-bukti    { color: #4E342E; }
    .label-tindakan { color: #1B5E20; }

    /* Recommendation card */
    .rec-card {
        background: #FFFFFF;
        border: 1px solid #E0E0E0;
        border-radius: 8px;
        margin-bottom: 12px;
        overflow: hidden;
    }
    .rec-header {
        padding: 10px 16px;
        font-weight: 700;
        font-size: 0.9rem;
        color: #212121;
        background: #FAFAFA;
        border-bottom: 1px solid #E0E0E0;
    }
    .rec-section {
        padding: 8px 16px;
        border-bottom: 1px solid #F5F5F5;
        font-size: 0.88rem;
        color: #333333;
    }
    .rec-section:last-child { border-bottom: none; }

    /* KPI semantic color variants */
    .kpi-danger {
        font-size: 1.7rem; font-weight: 700; line-height: 1.2;
        color: #C62828;
    }
    .kpi-warn {
        font-size: 1.7rem; font-weight: 700; line-height: 1.2;
        color: #E65100;
    }
    .kpi-blue {
        color: #1565C0;
    }

    /* Rec subtitle & number */
    .rec-subtitle { color: #757575; font-weight: normal; }
    .rec-num      { color: #9E9E9E; font-size: 0.8rem; }

    /* ================================================================== */
    /* DARK MODE — [data-theme="dark"] is set by Streamlit on <body>/<html> */
    /* Target every custom class with a direct descendant override.         */
    /* ================================================================== */

    [data-theme="dark"] .section-header {
        color: #A5D6A7;
        border-bottom-color: #388E3C;
    }

    [data-theme="dark"] .kpi-card {
        background: #1E2530;
        border-color: #2D4A2D;
        border-left-color: #4CAF50;
    }
    [data-theme="dark"] .kpi-label { color: #90A4AE; }
    [data-theme="dark"] .kpi-value { color: #A5D6A7; }
    [data-theme="dark"] .kpi-sub   { color: #78909C; }

    [data-theme="dark"] .insight-header {
        background: #1A2E1A;
        border-color: #2D5A2D;
        border-left-color: #4CAF50;
        color: #A5D6A7;
    }
    [data-theme="dark"] .insight-body {
        background: #1E2530;
        border-color: #2D3748;
    }
    [data-theme="dark"] .insight-section {
        border-bottom-color: #2D3748;
    }
    [data-theme="dark"] .label-temuan   { color: #63B3ED; }
    [data-theme="dark"] .label-bukti    { color: #F6AD55; }
    [data-theme="dark"] .label-tindakan { color: #68D391; }

    [data-theme="dark"] .rec-card {
        background: #1E2530;
        border-color: #2D3748;
    }
    [data-theme="dark"] .rec-header {
        background: #161B22;
        border-bottom-color: #2D3748;
        color: #E2E8F0;
    }
    [data-theme="dark"] .rec-section {
        border-bottom-color: #252D3A;
        color: #CBD5E0;
    }

    [data-theme="dark"] .kpi-danger  { color: #EF9A9A; }
    [data-theme="dark"] .kpi-warn    { color: #FFCC80; }
    [data-theme="dark"] .kpi-blue    { color: #63B3ED; }
    [data-theme="dark"] .rec-subtitle { color: #546E7A; }
    [data-theme="dark"] .rec-num      { color: #607D8B; }

    /* Streamlit page & sidebar background */
    [data-theme="dark"] .main              { background-color: #0E1117; }
    [data-theme="dark"] [data-testid="stSidebar"] { background-color: #161B22; }

    /* ================================================================== */
    /* Misc                                                                  */
    /* ================================================================== */
    footer {visibility: hidden;}
    .js-plotly-plot {border-radius: 8px;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------
DATA_PATH = "data/food_waste.csv"


@st.cache_data
def load_data() -> pd.DataFrame:
    if not os.path.exists(DATA_PATH):
        st.error(
            "File dataset tidak ditemukan. Jalankan `python generate_dataset.py` terlebih dahulu."
        )
        st.stop()
    df = pd.read_csv(DATA_PATH, parse_dates=["date"])
    return df


df_full = load_data()

# ---------------------------------------------------------------------------
# Sidebar — Filter
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🌿 FoodRescue AI")
    st.caption("Food Waste Intelligence Dashboard")
    st.divider()

    st.markdown("### 🔍 Filter Data")

    # Filter tanggal
    min_date = df_full["date"].min().date()
    max_date = df_full["date"].max().date()
    date_range = st.date_input(
        "Rentang Tanggal",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date, end_date = min_date, max_date

    # Filter outlet
    outlets = ["Semua"] + sorted(df_full["outlet"].unique().tolist())
    selected_outlet = st.multiselect(
        "Outlet",
        options=outlets[1:],
        default=outlets[1:],
    )

    # Filter kategori
    categories = sorted(df_full["food_category"].unique().tolist())
    selected_category = st.multiselect(
        "Kategori Makanan",
        options=categories,
        default=categories,
    )

    # Filter penyebab
    reasons = sorted(df_full["waste_reason"].unique().tolist())
    selected_reason = st.multiselect(
        "Penyebab Waste",
        options=reasons,
        default=reasons,
    )

    st.divider()
    st.caption("⚠️ Dataset bersifat **sintetis** (simulasi). Agent menggunakan pendekatan **rule-based**.")

# ---------------------------------------------------------------------------
# Terapkan filter
# ---------------------------------------------------------------------------
df = df_full.copy()
df = df[
    (df["date"].dt.date >= start_date)
    & (df["date"].dt.date <= end_date)
]
if selected_outlet:
    df = df[df["outlet"].isin(selected_outlet)]
if selected_category:
    df = df[df["food_category"].isin(selected_category)]
if selected_reason:
    df = df[df["waste_reason"].isin(selected_reason)]

# Guard
if df.empty:
    st.warning("⚠️ Tidak ada data yang cocok dengan filter yang dipilih. Silakan perluas filter.")
    st.stop()

stats = get_summary_stats(df)

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .app-title       { font-size:1.6rem; font-weight:800; color:#1B5E20; line-height:1.1; }
    .app-subtitle    { font-size:0.9rem; color:#616161; }
    [data-theme="dark"] .app-title    { color:#A5D6A7; }
    [data-theme="dark"] .app-subtitle { color:#90A4AE; }
    .page-footer { text-align:center; color:#757575; font-size:0.78rem; padding:8px 0 16px 0; }
    [data-theme="dark"] .page-footer { color:#546E7A; }
    </style>
    <div style="display:flex; align-items:center; gap:12px; margin-bottom:4px;">
        <span style="font-size:2rem;">🌿</span>
        <div>
            <div class="app-title">FoodRescue AI</div>
            <div class="app-subtitle">Food Waste Intelligence Dashboard — IBM SkillsBuild × Hacktiv8</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.divider()

# ---------------------------------------------------------------------------
# KPI Cards
# ---------------------------------------------------------------------------
st.markdown('<div class="section-header">📊 Ringkasan Utama</div>', unsafe_allow_html=True)

k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">Total Food Waste</div>
            <div class="kpi-value">{stats['total_waste_kg']:,.1f} kg</div>
            <div class="kpi-sub">dari {stats['total_produced_kg']:,.1f} kg produksi</div>
        </div>""",
        unsafe_allow_html=True,
    )

with k2:
    st.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">Total Kerugian Finansial</div>
            <div class="kpi-value">Rp {stats['total_financial_loss']:,.0f}</div>
            <div class="kpi-sub">ribuan IDR</div>
        </div>""",
        unsafe_allow_html=True,
    )

with k3:
    if stats["waste_rate_pct"] > 20:
        waste_cls = "kpi-danger"
    elif stats["waste_rate_pct"] > 10:
        waste_cls = "kpi-warn"
    else:
        waste_cls = "kpi-value"
    st.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">Waste Rate</div>
            <div class="{waste_cls}">{stats['waste_rate_pct']:.1f}%</div>
            <div class="kpi-sub">dari total produksi</div>
        </div>""",
        unsafe_allow_html=True,
    )

with k4:
    st.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">Potensi Pemulihan</div>
            <div class="kpi-value kpi-blue">{stats['total_recoverable_kg']:,.1f} kg</div>
            <div class="kpi-sub">{stats['total_recoverable_kg']/stats['total_waste_kg']*100:.1f}% dari total waste</div>
        </div>""",
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Baris 1: Line chart tren + Donut penyebab
# ---------------------------------------------------------------------------
st.markdown('<div class="section-header">📈 Tren & Distribusi</div>', unsafe_allow_html=True)

col_trend, col_donut = st.columns([3, 2])

with col_trend:
    trend_df = (
        df.groupby(df["date"].dt.date)
        .agg(waste_kg=("waste_kg", "sum"))
        .reset_index()
        .rename(columns={"date": "Tanggal", "waste_kg": "Food Waste (kg)"})
    )
    # 7-day rolling average
    trend_df = trend_df.sort_values("Tanggal")
    trend_df["Rata-rata 7 Hari"] = trend_df["Food Waste (kg)"].rolling(7, min_periods=1).mean().round(2)

    fig_trend = go.Figure()
    fig_trend.add_trace(
        go.Scatter(
            x=trend_df["Tanggal"],
            y=trend_df["Food Waste (kg)"],
            mode="lines",
            name="Harian",
            line=dict(color=COLOR_ACCENT, width=1.2),
            opacity=0.7,
        )
    )
    fig_trend.add_trace(
        go.Scatter(
            x=trend_df["Tanggal"],
            y=trend_df["Rata-rata 7 Hari"],
            mode="lines",
            name="MA 7 Hari",
            line=dict(color=COLOR_PRIMARY, width=2.5),
        )
    )
    fig_trend.update_layout(
        title="Tren Harian Food Waste",
        xaxis_title="Tanggal",
        yaxis_title="Waste (kg)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=20, r=20, t=50, b=20),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(size=11),
        height=320,
    )
    fig_trend.update_xaxes(showgrid=True, gridcolor="#F0F0F0")
    fig_trend.update_yaxes(showgrid=True, gridcolor="#F0F0F0")
    st.plotly_chart(fig_trend, use_container_width=True)

with col_donut:
    reason_df = (
        df.groupby("waste_reason")
        .agg(waste_kg=("waste_kg", "sum"))
        .reset_index()
        .sort_values("waste_kg", ascending=False)
    )
    fig_donut = go.Figure(
        go.Pie(
            labels=reason_df["waste_reason"],
            values=reason_df["waste_kg"].round(2),
            hole=0.52,
            marker=dict(colors=PLOTLY_COLORS[:len(reason_df)]),
            textinfo="percent",
            hovertemplate="%{label}: %{value:.1f} kg (%{percent})<extra></extra>",
        )
    )
    fig_donut.update_layout(
        title="Penyebab Food Waste",
        legend=dict(orientation="v", x=0.75, y=0.5),
        margin=dict(l=10, r=10, t=50, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(size=11),
        height=320,
    )
    st.plotly_chart(fig_donut, use_container_width=True)

# ---------------------------------------------------------------------------
# Baris 2: Bar outlet + Bar kategori
# ---------------------------------------------------------------------------
st.markdown('<div class="section-header">🏪 Outlet & Kategori</div>', unsafe_allow_html=True)

col_outlet, col_cat = st.columns(2)

with col_outlet:
    outlet_df = (
        df.groupby("outlet")
        .agg(waste_kg=("waste_kg", "sum"), loss=("financial_loss", "sum"))
        .reset_index()
        .sort_values("waste_kg", ascending=True)
    )
    fig_outlet = go.Figure(
        go.Bar(
            x=outlet_df["waste_kg"].round(2),
            y=outlet_df["outlet"],
            orientation="h",
            marker_color=COLOR_SECONDARY,
            hovertemplate="%{y}: %{x:.1f} kg<extra></extra>",
            text=outlet_df["waste_kg"].round(1).astype(str) + " kg",
            textposition="outside",
        )
    )
    fig_outlet.update_layout(
        title="Food Waste per Outlet",
        xaxis_title="Total Waste (kg)",
        yaxis_title="",
        margin=dict(l=20, r=60, t=50, b=20),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(size=11),
        height=300,
    )
    fig_outlet.update_xaxes(showgrid=True, gridcolor="#F0F0F0")
    st.plotly_chart(fig_outlet, use_container_width=True)

with col_cat:
    cat_df = (
        df.groupby("food_category")
        .agg(waste_kg=("waste_kg", "sum"), loss=("financial_loss", "sum"))
        .reset_index()
        .sort_values("waste_kg", ascending=True)
    )
    fig_cat = go.Figure(
        go.Bar(
            x=cat_df["waste_kg"].round(2),
            y=cat_df["food_category"],
            orientation="h",
            marker_color=COLOR_PRIMARY,
            hovertemplate="%{y}: %{x:.1f} kg<extra></extra>",
            text=cat_df["waste_kg"].round(1).astype(str) + " kg",
            textposition="outside",
        )
    )
    fig_cat.update_layout(
        title="Food Waste per Kategori Makanan",
        xaxis_title="Total Waste (kg)",
        yaxis_title="",
        margin=dict(l=20, r=60, t=50, b=20),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(size=11),
        height=300,
    )
    fig_cat.update_xaxes(showgrid=True, gridcolor="#F0F0F0")
    st.plotly_chart(fig_cat, use_container_width=True)

# ---------------------------------------------------------------------------
# Top 10 makanan kerugian terbesar
# ---------------------------------------------------------------------------
st.markdown('<div class="section-header">💸 Top 10 Makanan — Kerugian Finansial Terbesar</div>', unsafe_allow_html=True)

top_foods = analyze_top_foods(df, top_n=10)
fig_top = go.Figure(
    go.Bar(
        x=top_foods["total_loss"],
        y=top_foods["food_name"] + " (" + top_foods["food_category"] + ")",
        orientation="h",
        marker_color=[PLOTLY_COLORS[i % len(PLOTLY_COLORS)] for i in range(len(top_foods))],
        hovertemplate="%{y}<br>Kerugian: Rp %{x:,.0f}<extra></extra>",
    )
)
fig_top.update_layout(
    xaxis_title="Total Kerugian Finansial (Rp ribuan)",
    yaxis_title="",
    yaxis=dict(autorange="reversed"),
    margin=dict(l=20, r=20, t=20, b=20),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(size=11),
    height=360,
)
fig_top.update_xaxes(showgrid=True, gridcolor="#F0F0F0")
st.plotly_chart(fig_top, use_container_width=True)

# ---------------------------------------------------------------------------
# Tabel dataset interaktif
# ---------------------------------------------------------------------------
st.markdown('<div class="section-header">📋 Data Transaksi</div>', unsafe_allow_html=True)

col_tbl_info, col_tbl_btn = st.columns([3, 1])
with col_tbl_info:
    st.caption(f"Menampilkan {len(df):,} dari {len(df_full):,} transaksi setelah filter diterapkan.")
with col_tbl_btn:
    csv_export = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Unduh CSV",
        data=csv_export,
        file_name="food_waste_filtered.csv",
        mime="text/csv",
    )

display_cols = [
    "record_id", "date", "outlet", "food_category", "food_name",
    "produced_kg", "sold_kg", "waste_kg", "waste_reason",
    "cost_per_kg", "financial_loss", "recoverable_kg", "day_type",
]
st.dataframe(
    df[display_cols].sort_values("date", ascending=False).head(200),
    use_container_width=True,
    height=360,
    column_config={
        "record_id": st.column_config.TextColumn("ID"),
        "date": st.column_config.DateColumn("Tanggal"),
        "outlet": "Outlet",
        "food_category": "Kategori",
        "food_name": "Nama Makanan",
        "produced_kg": st.column_config.NumberColumn("Produksi (kg)", format="%.2f"),
        "sold_kg": st.column_config.NumberColumn("Terjual (kg)", format="%.2f"),
        "waste_kg": st.column_config.NumberColumn("Waste (kg)", format="%.2f"),
        "waste_reason": "Penyebab",
        "cost_per_kg": st.column_config.NumberColumn("Biaya/kg (Rp)", format="%.2f"),
        "financial_loss": st.column_config.NumberColumn("Kerugian (Rp)", format="%.2f"),
        "recoverable_kg": st.column_config.NumberColumn("Pulihkan (kg)", format="%.2f"),
        "day_type": "Tipe Hari",
    },
)

# ---------------------------------------------------------------------------
# Smart Analysis Agent
# ---------------------------------------------------------------------------
st.divider()
st.markdown('<div class="section-header">🤖 Smart Analysis Agent</div>', unsafe_allow_html=True)
st.caption(
    "Agent berbasis aturan (rule-based) yang menganalisis data secara otomatis dan menghasilkan "
    "rekomendasi berdasarkan hasil analisis aktual. Tidak menggunakan LLM/API berbayar."
)

agent_col1, agent_col2 = st.columns([1, 1])

with agent_col1:
    st.markdown("**Pilih Pertanyaan Analisis:**")
    selected_q = st.selectbox(
        "Pertanyaan",
        options=QUESTIONS,
        label_visibility="collapsed",
    )
    custom_q = st.text_input(
        "Atau ketik pertanyaan sendiri:",
        placeholder="Contoh: outlet mana yang paling boros?",
    )
    run_q = custom_q.strip() if custom_q.strip() else selected_q
    ask_btn = st.button("🔍 Analisis", type="primary", use_container_width=True)

with agent_col2:
    st.markdown("**Generate Semua Rekomendasi:**")
    st.write("Hasilkan rekomendasi komprehensif berdasarkan seluruh analisis dataset yang telah difilter.")
    gen_btn = st.button("⚡ Generate Insights", type="secondary", use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

# --- Jalankan analisis pertanyaan ---
if ask_btn:
    with st.spinner("Menganalisis data..."):
        result = answer_question(df, run_q)

    # Render header
    st.markdown(
        f'<div class="insight-header">📌 {result["judul"]}</div>',
        unsafe_allow_html=True,
    )
    # Render 3-part body using Streamlit native markdown (supports bold/lists)
    with st.container():
        st.markdown(
            '<div class="insight-body">',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="insight-section">'
            '<div class="insight-label label-temuan">🔎 Temuan Utama</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown(result["temuan"])
        st.markdown(
            '<div class="insight-section">'
            '<div class="insight-label label-bukti">📊 Bukti Numerik</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown(result["bukti"])
        st.markdown(
            '<div class="insight-section">'
            '<div class="insight-label label-tindakan">✅ Rekomendasi Tindakan</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown(result["tindakan"])
        st.markdown('</div>', unsafe_allow_html=True)

    if result["data"] is not None:
        st.dataframe(result["data"], use_container_width=True, height=220)

# --- Generate semua rekomendasi ---
if gen_btn:
    with st.spinner("Menghasilkan rekomendasi..."):
        recs = generate_recommendations(df)

    st.markdown(
        f"#### 💡 Rekomendasi Pengurangan Food Waste<br>"
        f"<small class='rec-subtitle'>Diurutkan berdasarkan besarnya kerugian finansial — {len(recs)} rekomendasi dari data yang difilter</small>",
        unsafe_allow_html=True,
    )

    for i, rec in enumerate(recs, 1):
        st.markdown(
            f'<div class="rec-card">'
            f'<div class="rec-header">'
            f'<span class="rec-num">#{i}</span> &nbsp;'
            f'{rec["prioritas"]} &nbsp;|&nbsp; {rec["judul"]}'
            f'</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="rec-section">'
            '<span class="insight-label label-temuan">🔎 Temuan Utama</span>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown(rec["temuan"])
        st.markdown(
            '<div class="rec-section">'
            '<span class="insight-label label-bukti">📊 Bukti Numerik</span>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown(rec["bukti"])
        st.markdown(
            '<div class="rec-section">'
            '<span class="insight-label label-tindakan">✅ Rekomendasi Tindakan</span>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown(rec["tindakan"])
        st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.divider()
st.markdown(
    """
    <div class="page-footer">
        🌿 <strong>FoodRescue AI</strong> &nbsp;|&nbsp;
        IBM SkillsBuild × Hacktiv8 Capstone Project &nbsp;|&nbsp;
        Dataset: Sintetis (seed=42) &nbsp;|&nbsp;
        Agent: Rule-Based
    </div>
    """,
    unsafe_allow_html=True,
)
