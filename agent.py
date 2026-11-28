"""
FoodRescue AI — Rule-Based Analysis Agent
Agent berbasis aturan untuk menganalisis data food waste dan menghasilkan rekomendasi.
Tidak menggunakan LLM/API berbayar.

Setiap insight mengandung tiga bagian terstruktur:
  - temuan   : kesimpulan utama dari analisis
  - bukti    : data numerik pendukung dari dataset yang sedang difilter
  - tindakan : rekomendasi aksi spesifik yang dapat dilakukan
"""

import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# Fungsi analisis inti
# ---------------------------------------------------------------------------

def get_summary_stats(df: pd.DataFrame) -> dict:
    """Hitung ringkasan statistik utama dari dataset."""
    total_waste = df["waste_kg"].sum()
    total_produced = df["produced_kg"].sum()
    total_loss = df["financial_loss"].sum()
    total_recoverable = df["recoverable_kg"].sum()
    waste_rate = (total_waste / total_produced * 100) if total_produced > 0 else 0

    return {
        "total_waste_kg": round(total_waste, 2),
        "total_produced_kg": round(total_produced, 2),
        "total_financial_loss": round(total_loss, 2),
        "total_recoverable_kg": round(total_recoverable, 2),
        "waste_rate_pct": round(waste_rate, 2),
        "n_records": len(df),
    }


def analyze_top_outlets(df: pd.DataFrame, top_n: int = 3) -> pd.DataFrame:
    """Identifikasi outlet dengan food waste tertinggi."""
    result = (
        df.groupby("outlet")
        .agg(
            total_waste_kg=("waste_kg", "sum"),
            total_loss=("financial_loss", "sum"),
            avg_waste_rate=("waste_kg", lambda x: (x.sum() / df.loc[x.index, "produced_kg"].sum() * 100)),
        )
        .sort_values("total_loss", ascending=False)
        .head(top_n)
        .reset_index()
    )
    result["total_waste_kg"] = result["total_waste_kg"].round(2)
    result["total_loss"] = result["total_loss"].round(2)
    result["avg_waste_rate"] = result["avg_waste_rate"].round(2)
    return result


def analyze_top_categories(df: pd.DataFrame, top_n: int = 3) -> pd.DataFrame:
    """Identifikasi kategori makanan dengan food waste tertinggi."""
    result = (
        df.groupby("food_category")
        .agg(
            total_waste_kg=("waste_kg", "sum"),
            total_loss=("financial_loss", "sum"),
        )
        .sort_values("total_loss", ascending=False)
        .head(top_n)
        .reset_index()
    )
    result["total_waste_kg"] = result["total_waste_kg"].round(2)
    result["total_loss"] = result["total_loss"].round(2)
    return result


def analyze_waste_reasons(df: pd.DataFrame) -> pd.DataFrame:
    """Analisis distribusi penyebab food waste."""
    result = (
        df.groupby("waste_reason")
        .agg(
            total_waste_kg=("waste_kg", "sum"),
            count=("record_id", "count"),
            total_loss=("financial_loss", "sum"),
        )
        .sort_values("total_loss", ascending=False)
        .reset_index()
    )
    total_waste = result["total_waste_kg"].sum()
    total_loss = result["total_loss"].sum()
    result["pct_waste"] = (result["total_waste_kg"] / total_waste * 100).round(2)
    result["pct_loss"] = (result["total_loss"] / total_loss * 100).round(2)
    # keep legacy column name for backward compat
    result["pct"] = result["pct_waste"]
    return result


def analyze_top_foods(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """Top N makanan dengan kerugian finansial terbesar."""
    result = (
        df.groupby(["food_name", "food_category"])
        .agg(
            total_waste_kg=("waste_kg", "sum"),
            total_loss=("financial_loss", "sum"),
        )
        .sort_values("total_loss", ascending=False)
        .head(top_n)
        .reset_index()
    )
    result["total_waste_kg"] = result["total_waste_kg"].round(2)
    result["total_loss"] = result["total_loss"].round(2)
    return result


def analyze_day_type(df: pd.DataFrame) -> pd.DataFrame:
    """Bandingkan food waste antara Weekday dan Weekend."""
    result = (
        df.groupby("day_type")
        .agg(
            total_waste_kg=("waste_kg", "sum"),
            total_loss=("financial_loss", "sum"),
            avg_waste_kg=("waste_kg", "mean"),
        )
        .sort_values("total_loss", ascending=False)
        .reset_index()
    )
    result["total_waste_kg"] = result["total_waste_kg"].round(2)
    result["total_loss"] = result["total_loss"].round(2)
    result["avg_waste_kg"] = result["avg_waste_kg"].round(2)
    return result


def analyze_monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Tren bulanan food waste."""
    temp = df.copy()
    temp["month"] = temp["date"].dt.to_period("M").astype(str)
    result = (
        temp.groupby("month")
        .agg(
            total_waste_kg=("waste_kg", "sum"),
            total_loss=("financial_loss", "sum"),
        )
        .reset_index()
        .sort_values("month")
    )
    result["total_waste_kg"] = result["total_waste_kg"].round(2)
    result["total_loss"] = result["total_loss"].round(2)
    return result


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _fmt_idr(value: float) -> str:
    return f"Rp {value:,.0f}".replace(",", ".")


def _get_reason_advice(reason: str) -> str:
    advice = {
        "Overproduction": (
            "Terapkan demand forecasting berbasis data historis penjualan harian, "
            "kurangi ukuran batch produksi awal dan lakukan top-up bertahap, "
            "serta aktifkan sistem pre-order untuk menu utama."
        ),
        "Kadaluarsa": (
            "Implementasikan sistem FIFO (First In First Out) secara ketat, "
            "pasang label tanggal pada setiap stok, dan sesuaikan frekuensi pembelian bahan "
            "baku agar tidak melampaui kapasitas konsumsi harian."
        ),
        "Kerusakan Penyimpanan": (
            "Audit suhu dan kelembaban cold storage setiap shift, perbaiki segel kulkas/freezer "
            "yang bocor, dan latih staf dalam prosedur pengemasan ulang bahan baku yang benar."
        ),
        "Sisa Pelanggan": (
            "Evaluasi standar ukuran porsi dengan survei kepuasan pelanggan, "
            "tambahkan opsi pilihan porsi (kecil/reguler/besar) di menu, "
            "dan pasang informasi edukasi pengurangan food waste di meja makan."
        ),
        "Kesalahan Persiapan": (
            "Standarisasi resep dengan kartu resep tercetak di setiap stasiun dapur, "
            "terapkan pelatihan dapur bulanan untuk staf baru maupun lama, "
            "dan lakukan quality check visual sebelum makanan keluar dari dapur."
        ),
    }
    return advice.get(reason, "Lakukan evaluasi mendalam dan audit proses untuk menentukan tindakan korektif.")


# ---------------------------------------------------------------------------
# Pembangkit rekomendasi — terstruktur 3 bagian, diurutkan berdasarkan kerugian
# ---------------------------------------------------------------------------

def generate_recommendations(df: pd.DataFrame) -> list[dict]:
    """
    Hasilkan daftar rekomendasi terstruktur berdasarkan hasil analisis aktual.

    Setiap item:
        judul     : str — judul singkat rekomendasi
        temuan    : str — kesimpulan utama dari analisis
        bukti     : str — data numerik spesifik dari dataset yang difilter
        tindakan  : str — langkah aksi yang spesifik dan dapat dilakukan
        kerugian  : float — total kerugian finansial terkait (untuk sorting)
        prioritas : str — label prioritas visual
    """
    recs = []
    stats = get_summary_stats(df)

    # --- Analisis semua dimensi sekaligus ---
    reasons_all = analyze_waste_reasons(df)
    outlets_all = analyze_top_outlets(df, top_n=len(df["outlet"].unique()))
    categories_all = analyze_top_categories(df, top_n=len(df["food_category"].unique()))
    top_food = analyze_top_foods(df, top_n=1)

    top_reason = reasons_all.iloc[0]
    second_reason = reasons_all.iloc[1] if len(reasons_all) > 1 else None
    top_outlet = outlets_all.iloc[0]
    top_cat = categories_all.iloc[0]
    recovery_pct = (
        stats["total_recoverable_kg"] / stats["total_waste_kg"] * 100
        if stats["total_waste_kg"] > 0 else 0
    )

    # --- Rekomendasi A: Penyebab waste terbesar ---
    second_bukti = (
        f" Penyebab kedua adalah {second_reason['waste_reason']} "
        f"({_fmt_idr(second_reason['total_loss'])}, {second_reason['pct_loss']:.1f}% kerugian)."
        if second_reason is not None else ""
    )
    recs.append({
        "judul": f"Atasi Penyebab Utama: {top_reason['waste_reason']}",
        "temuan": (
            f"Penyebab **{top_reason['waste_reason']}** adalah sumber kerugian terbesar "
            f"dalam dataset yang sedang difilter, menyumbang "
            f"{top_reason['pct_loss']:.1f}% dari total kerugian finansial."
        ),
        "bukti": (
            f"- Kerugian akibat {top_reason['waste_reason']}: **{_fmt_idr(top_reason['total_loss'])}** "
            f"({top_reason['pct_loss']:.1f}% total kerugian)\n"
            f"- Jumlah waste: **{top_reason['total_waste_kg']:.1f} kg** "
            f"({top_reason['pct_waste']:.1f}% total waste)\n"
            f"- Jumlah kejadian: **{top_reason['count']} transaksi**"
            + (f"\n{second_bukti}" if second_bukti else "")
        ),
        "tindakan": _get_reason_advice(top_reason["waste_reason"]),
        "kerugian": float(top_reason["total_loss"]),
        "prioritas": "🔴 Tinggi",
    })

    # --- Rekomendasi B: Outlet bermasalah ---
    second_outlet = outlets_all.iloc[1] if len(outlets_all) > 1 else None
    outlet_share = top_outlet["total_loss"] / stats["total_financial_loss"] * 100 if stats["total_financial_loss"] > 0 else 0
    second_outlet_bukti = (
        f"\n- Outlet kedua: **{second_outlet['outlet']}** — {_fmt_idr(second_outlet['total_loss'])}"
        if second_outlet is not None else ""
    )
    recs.append({
        "judul": f"Perbaiki Operasional {top_outlet['outlet']}",
        "temuan": (
            f"**{top_outlet['outlet']}** mencatat kerugian finansial tertinggi di antara semua outlet "
            f"yang aktif dalam filter saat ini, berkontribusi {outlet_share:.1f}% dari total kerugian."
        ),
        "bukti": (
            f"- Kerugian: **{_fmt_idr(top_outlet['total_loss'])}** ({outlet_share:.1f}% dari total)\n"
            f"- Total waste: **{top_outlet['total_waste_kg']:.1f} kg**\n"
            f"- Rata-rata waste rate: **{top_outlet['avg_waste_rate']:.1f}%**"
            + second_outlet_bukti
        ),
        "tindakan": (
            f"Lakukan audit operasional menyeluruh di **{top_outlet['outlet']}**: "
            "review standar porsi, jadwal produksi, dan kondisi penyimpanan. "
            "Tetapkan target penurunan waste rate 5% dalam 30 hari dan pantau progress mingguan."
        ),
        "kerugian": float(top_outlet["total_loss"]),
        "prioritas": "🔴 Tinggi",
    })

    # --- Rekomendasi C: Kategori makanan termahal ---
    cat_share = top_cat["total_loss"] / stats["total_financial_loss"] * 100 if stats["total_financial_loss"] > 0 else 0
    recs.append({
        "judul": f"Optimalkan Produksi {top_cat['food_category']}",
        "temuan": (
            f"Kategori **{top_cat['food_category']}** menyumbang kerugian finansial terbesar "
            f"di antara semua kategori makanan, mencapai {cat_share:.1f}% dari total kerugian."
        ),
        "bukti": (
            f"- Kerugian: **{_fmt_idr(top_cat['total_loss'])}** ({cat_share:.1f}% dari total)\n"
            f"- Total waste: **{top_cat['total_waste_kg']:.1f} kg**\n"
            + (
                f"- Kategori kedua: **{categories_all.iloc[1]['food_category']}** — "
                f"{_fmt_idr(categories_all.iloc[1]['total_loss'])}"
                if len(categories_all) > 1 else ""
            )
        ),
        "tindakan": (
            f"Terapkan sistem FIFO pada stok **{top_cat['food_category']}**, "
            "sesuaikan volume produksi dengan data penjualan historis 2 minggu terakhir, "
            "dan lakukan menu engineering untuk mengganti atau mengurangi item dengan margin rendah dan waste tinggi."
        ),
        "kerugian": float(top_cat["total_loss"]),
        "prioritas": "🟡 Sedang",
    })

    # --- Rekomendasi D: Item makanan dengan kerugian tertinggi ---
    if not top_food.empty:
        food_item = top_food.iloc[0]
        food_share = food_item["total_loss"] / stats["total_financial_loss"] * 100 if stats["total_financial_loss"] > 0 else 0
        recs.append({
            "judul": f"Prioritaskan Review Menu: {food_item['food_name']}",
            "temuan": (
                f"**{food_item['food_name']}** ({food_item['food_category']}) adalah item tunggal "
                f"dengan kerugian finansial terbesar, berkontribusi {food_share:.1f}% dari total kerugian."
            ),
            "bukti": (
                f"- Kerugian item ini: **{_fmt_idr(food_item['total_loss'])}** ({food_share:.1f}% dari total)\n"
                f"- Total waste item: **{food_item['total_waste_kg']:.1f} kg**\n"
                f"- Kategori: **{food_item['food_category']}**"
            ),
            "tindakan": (
                f"Kurangi volume produksi **{food_item['food_name']}** sebesar 15–20% "
                "dan pantau sell-through rate harian selama 2 minggu. "
                "Jika waste tetap tinggi, pertimbangkan untuk menyesuaikan harga jual, "
                "mengubah ukuran porsi, atau menghapus item dari menu."
            ),
            "kerugian": float(food_item["total_loss"]),
            "prioritas": "🟡 Sedang",
        })

    # --- Rekomendasi E: Program pemulihan makanan ---
    recs.append({
        "judul": "Aktifkan Program Pemulihan Makanan",
        "temuan": (
            f"Sebanyak **{stats['total_recoverable_kg']:.1f} kg** ({recovery_pct:.1f}% dari total waste) "
            "masih dapat dipulihkan dan dialihkan ke program donasi atau composting, "
            "mengurangi kerugian sosial dan lingkungan."
        ),
        "bukti": (
            f"- Total waste terkini: **{stats['total_waste_kg']:.1f} kg**\n"
            f"- Estimasi makanan dapat dipulihkan: **{stats['total_recoverable_kg']:.1f} kg** "
            f"({recovery_pct:.1f}%)\n"
            f"- Kerugian finansial total yang bisa dikurangi dampaknya: "
            f"**{_fmt_idr(stats['total_financial_loss'] * recovery_pct / 100)}**"
        ),
        "tindakan": (
            "Jalin kerja sama dengan bank makanan atau lembaga sosial lokal untuk penjemputan harian, "
            "siapkan area penyimpanan khusus makanan recoverable, "
            "dan dokumentasikan donasi untuk pelaporan ESG dan potensi keringanan pajak."
        ),
        "kerugian": float(stats["total_financial_loss"] * recovery_pct / 100),
        "prioritas": "🟢 Rendah",
    })

    # --- Rekomendasi F: Efisiensi operasional keseluruhan ---
    if stats["waste_rate_pct"] > 20:
        level = "sangat tinggi (di atas 20%)"
        action = (
            "Segera bentuk tim khusus food waste reduction, implementasikan sistem manajemen "
            "inventaris digital dengan notifikasi real-time, dan adakan pelatihan staf dapur "
            "dalam 2 minggu ke depan."
        )
        prio = "🔴 Tinggi"
    elif stats["waste_rate_pct"] > 10:
        level = "di atas rata-rata industri (10–20%)"
        action = (
            "Tingkatkan akurasi forecasting permintaan dengan menganalisis pola penjualan "
            "per hari dan per jam, perbaiki SOP persiapan makanan, dan lakukan review "
            "mingguan terhadap item dengan waste rate tertinggi."
        )
        prio = "🟡 Sedang"
    else:
        level = "dalam batas wajar (di bawah 10%)"
        action = (
            "Pertahankan praktik manajemen saat ini, lanjutkan monitoring tren bulanan, "
            "dan tetapkan target penurunan bertahap 1–2% per kuartal."
        )
        prio = "🟢 Rendah"

    recs.append({
        "judul": "Tingkatkan Efisiensi Operasional Keseluruhan",
        "temuan": (
            f"Waste rate keseluruhan pada data yang difilter sebesar "
            f"**{stats['waste_rate_pct']:.1f}%** — {level}."
        ),
        "bukti": (
            f"- Waste rate: **{stats['waste_rate_pct']:.1f}%** dari total produksi\n"
            f"- Total produksi: **{stats['total_produced_kg']:,.1f} kg**\n"
            f"- Total waste: **{stats['total_waste_kg']:,.1f} kg**\n"
            f"- Total kerugian: **{_fmt_idr(stats['total_financial_loss'])}**"
        ),
        "tindakan": action,
        "kerugian": float(stats["total_financial_loss"]),
        "prioritas": prio,
    })

    # --- Urutkan berdasarkan kerugian finansial terbesar ke terkecil ---
    recs.sort(key=lambda r: r["kerugian"], reverse=True)

    return recs


# ---------------------------------------------------------------------------
# Interface agent utama
# ---------------------------------------------------------------------------

QUESTIONS = [
    "Apa penyebab terbesar food waste?",
    "Outlet mana yang paling bermasalah?",
    "Kategori makanan apa yang paling boros?",
    "Bagaimana tren food waste bulanan?",
    "Apa rekomendasi untuk mengurangi pemborosan?",
    "Bagaimana perbandingan waste di Weekday vs Weekend?",
    "Makanan apa yang menyebabkan kerugian terbesar?",
]


def answer_question(df: pd.DataFrame, question: str) -> dict:
    """
    Pilih fungsi analisis yang relevan berdasarkan pertanyaan.
    Kembalikan dict dengan struktur:
        judul    : str
        temuan   : str  — kesimpulan utama
        bukti    : str  — data numerik pendukung
        tindakan : str  — rekomendasi aksi spesifik
        data     : pd.DataFrame | None
    df adalah dataframe yang sudah difilter dari dashboard.
    """
    q = question.lower()
    stats = get_summary_stats(df)

    if "penyebab" in q or "alasan" in q or "kenapa" in q:
        data = analyze_waste_reasons(df)
        top = data.iloc[0]
        second = data.iloc[1] if len(data) > 1 else None
        return {
            "judul": "Analisis Penyebab Food Waste",
            "temuan": (
                f"Penyebab **{top['waste_reason']}** mendominasi kerugian finansial "
                f"dengan kontribusi {top['pct_loss']:.1f}% dari total kerugian "
                f"({_fmt_idr(top['total_loss'])}) dalam data yang difilter."
            ),
            "bukti": (
                f"- {top['waste_reason']}: **{top['total_waste_kg']:.1f} kg** "
                f"| Kerugian **{_fmt_idr(top['total_loss'])}** ({top['pct_loss']:.1f}%)\n"
                + (
                    f"- {second['waste_reason']}: **{second['total_waste_kg']:.1f} kg** "
                    f"| Kerugian **{_fmt_idr(second['total_loss'])}** ({second['pct_loss']:.1f}%)\n"
                    if second is not None else ""
                )
                + f"- Total {len(data)} penyebab tercatat dari **{stats['n_records']} transaksi**"
            ),
            "tindakan": _get_reason_advice(top["waste_reason"]),
            "data": data,
        }

    elif "outlet" in q or "restoran" in q or "kantin" in q or "kafe" in q:
        data = analyze_top_outlets(df, top_n=5)
        top = data.iloc[0]
        outlet_share = top["total_loss"] / stats["total_financial_loss"] * 100 if stats["total_financial_loss"] > 0 else 0
        second = data.iloc[1] if len(data) > 1 else None
        return {
            "judul": "Analisis Waste per Outlet",
            "temuan": (
                f"**{top['outlet']}** adalah outlet dengan kerugian finansial tertinggi, "
                f"menyumbang {outlet_share:.1f}% dari total kerugian dalam filter aktif."
            ),
            "bukti": (
                f"- {top['outlet']}: waste **{top['total_waste_kg']:.1f} kg** "
                f"| Kerugian **{_fmt_idr(top['total_loss'])}** | Waste rate **{top['avg_waste_rate']:.1f}%**\n"
                + (
                    f"- {second['outlet']}: waste **{second['total_waste_kg']:.1f} kg** "
                    f"| Kerugian **{_fmt_idr(second['total_loss'])}**\n"
                    if second is not None else ""
                )
                + f"- Total {len(data)} outlet dalam filter | Total kerugian: **{_fmt_idr(stats['total_financial_loss'])}**"
            ),
            "tindakan": (
                f"Lakukan audit operasional di **{top['outlet']}** dalam 2 minggu ke depan: "
                "tinjau SOP produksi, standar porsi, dan jadwal pemesanan bahan baku. "
                "Tetapkan KPI waste rate maksimal dan lakukan review mingguan."
            ),
            "data": data,
        }

    elif "rekomendasi" in q or "saran" in q or "kurangi" in q or "solusi" in q or "pemborosan" in q:
        recs = generate_recommendations(df)
        # Untuk pertanyaan rekomendasi, kembalikan sebagai teks gabungan
        lines = []
        for i, r in enumerate(recs, 1):
            lines.append(
                f"**{i}. {r['prioritas']} — {r['judul']}**\n"
                f"*Temuan:* {r['temuan']}\n"
                f"*Tindakan:* {r['tindakan']}"
            )
        return {
            "judul": "Rekomendasi Pengurangan Food Waste",
            "temuan": (
                f"Ditemukan **{len(recs)} area prioritas** berdasarkan analisis {stats['n_records']} "
                "transaksi dalam filter aktif. Rekomendasi diurutkan berdasarkan besarnya kerugian finansial."
            ),
            "bukti": (
                f"- Total kerugian finansial: **{_fmt_idr(stats['total_financial_loss'])}**\n"
                f"- Total waste: **{stats['total_waste_kg']:,.1f} kg** (waste rate {stats['waste_rate_pct']:.1f}%)\n"
                f"- Potensi pemulihan: **{stats['total_recoverable_kg']:,.1f} kg**"
            ),
            "tindakan": "\n\n".join(lines),
            "data": None,
        }

    elif "kerugian terbesar" in q or "finansial terbesar" in q:
        data = analyze_top_foods(df, top_n=10)
        top = data.iloc[0]
        food_share = top["total_loss"] / stats["total_financial_loss"] * 100 if stats["total_financial_loss"] > 0 else 0
        return {
            "judul": "Top 10 Makanan Penyebab Kerugian Terbesar",
            "temuan": (
                f"**{top['food_name']}** ({top['food_category']}) adalah item tunggal dengan kerugian "
                f"tertinggi, berkontribusi {food_share:.1f}% dari total kerugian finansial dalam filter aktif."
            ),
            "bukti": (
                f"- {top['food_name']}: waste **{top['total_waste_kg']:.1f} kg** "
                f"| Kerugian **{_fmt_idr(top['total_loss'])}** ({food_share:.1f}%)\n"
                + (
                    f"- {data.iloc[1]['food_name']}: waste **{data.iloc[1]['total_waste_kg']:.1f} kg** "
                    f"| Kerugian **{_fmt_idr(data.iloc[1]['total_loss'])}**\n"
                    if len(data) > 1 else ""
                )
                + f"- Kerugian kumulatif 10 item teratas: **{_fmt_idr(data['total_loss'].sum())}** "
                f"({data['total_loss'].sum() / stats['total_financial_loss'] * 100:.1f}% dari total)"
            ),
            "tindakan": (
                f"Kurangi volume produksi **{top['food_name']}** sebesar 15–20% dan pantau sell-through rate. "
                "Lakukan review harga, ukuran porsi, atau kelayakan item tetap ada di menu."
            ),
            "data": data,
        }

    elif "kategori" in q or "jenis" in q or "makanan apa" in q or "boros" in q:
        data = analyze_top_categories(df, top_n=6)
        top = data.iloc[0]
        cat_share = top["total_loss"] / stats["total_financial_loss"] * 100 if stats["total_financial_loss"] > 0 else 0
        second = data.iloc[1] if len(data) > 1 else None
        return {
            "judul": "Analisis Waste per Kategori Makanan",
            "temuan": (
                f"Kategori **{top['food_category']}** mencatat kerugian finansial tertinggi "
                f"({cat_share:.1f}% dari total) dalam data yang sedang difilter."
            ),
            "bukti": (
                f"- {top['food_category']}: waste **{top['total_waste_kg']:.1f} kg** "
                f"| Kerugian **{_fmt_idr(top['total_loss'])}** ({cat_share:.1f}%)\n"
                + (
                    f"- {second['food_category']}: waste **{second['total_waste_kg']:.1f} kg** "
                    f"| Kerugian **{_fmt_idr(second['total_loss'])}**\n"
                    if second is not None else ""
                )
                + f"- Total {len(data)} kategori | Total kerugian: **{_fmt_idr(stats['total_financial_loss'])}**"
            ),
            "tindakan": (
                f"Terapkan FIFO pada stok **{top['food_category']}**, sesuaikan volume produksi "
                "dengan data penjualan 14 hari terakhir, dan lakukan menu engineering "
                "untuk item dengan waste rate di atas rata-rata kategori."
            ),
            "data": data,
        }

    elif "tren" in q or "bulanan" in q or "waktu" in q or "bulan" in q:
        data = analyze_monthly_trend(df)
        max_month = data.loc[data["total_loss"].idxmax()]
        min_month = data.loc[data["total_loss"].idxmin()]
        avg_loss = data["total_loss"].mean()
        return {
            "judul": "Tren Food Waste Bulanan",
            "temuan": (
                f"Kerugian tertinggi terjadi pada **{max_month['month']}** "
                f"({_fmt_idr(max_month['total_loss'])}), sedangkan terendah pada "
                f"**{min_month['month']}** ({_fmt_idr(min_month['total_loss'])}). "
                f"Selisih antara puncak dan lembah sebesar "
                f"**{_fmt_idr(max_month['total_loss'] - min_month['total_loss'])}**."
            ),
            "bukti": (
                f"- Bulan kerugian tertinggi: **{max_month['month']}** — "
                f"{_fmt_idr(max_month['total_loss'])} ({max_month['total_waste_kg']:.1f} kg)\n"
                f"- Bulan kerugian terendah: **{min_month['month']}** — "
                f"{_fmt_idr(min_month['total_loss'])} ({min_month['total_waste_kg']:.1f} kg)\n"
                f"- Rata-rata kerugian bulanan: **{_fmt_idr(avg_loss)}**\n"
                f"- Periode data: **{data['month'].iloc[0]}** s.d. **{data['month'].iloc[-1]}**"
            ),
            "tindakan": (
                f"Investigasi penyebab lonjakan waste pada **{max_month['month']}** "
                "(apakah ada event khusus, perubahan menu, atau masalah operasional). "
                "Replikasi praktik terbaik dari bulan dengan waste terendah ke seluruh outlet."
            ),
            "data": data,
        }

    elif "weekday" in q or "weekend" in q or "hari" in q or "perbandingan" in q:
        data = analyze_day_type(df)
        if data.empty:
            top_day = {"day_type": "-", "total_loss": 0, "total_waste_kg": 0, "avg_waste_kg": 0}
        else:
            top_day = data.iloc[0].to_dict()
        loss_diff = data["total_loss"].max() - data["total_loss"].min() if len(data) > 1 else 0
        return {
            "judul": "Analisis Weekday vs Weekend",
            "temuan": (
                f"**{top_day['day_type']}** mencatat kerugian finansial lebih tinggi "
                f"({_fmt_idr(top_day['total_loss'])}). "
                f"Selisih kerugian antara Weekday dan Weekend sebesar **{_fmt_idr(loss_diff)}**."
            ),
            "bukti": "\n".join(
                f"- **{row['day_type']}**: waste {row['total_waste_kg']:.1f} kg "
                f"| Rata-rata {row['avg_waste_kg']:.2f} kg/transaksi "
                f"| Kerugian {_fmt_idr(row['total_loss'])}"
                for _, row in data.iterrows()
            ),
            "tindakan": (
                f"Sesuaikan volume produksi pada hari **{top_day['day_type']}** "
                "berdasarkan pola kunjungan historis. "
                "Jadwalkan lebih banyak koki/staf pada hari dengan produksi tinggi "
                "untuk meminimalkan kesalahan persiapan dan overproduction."
            ),
            "data": data,
        }

    elif "kerugian" in q or "finansial" in q or "terbesar" in q:
        data = analyze_top_foods(df, top_n=10)
        top = data.iloc[0]
        food_share = top["total_loss"] / stats["total_financial_loss"] * 100 if stats["total_financial_loss"] > 0 else 0
        return {
            "judul": "Top 10 Makanan Penyebab Kerugian Terbesar",
            "temuan": (
                f"**{top['food_name']}** ({top['food_category']}) adalah item tunggal dengan kerugian "
                f"tertinggi, berkontribusi {food_share:.1f}% dari total kerugian finansial dalam filter aktif."
            ),
            "bukti": (
                f"- {top['food_name']}: waste **{top['total_waste_kg']:.1f} kg** "
                f"| Kerugian **{_fmt_idr(top['total_loss'])}** ({food_share:.1f}%)\n"
                + (
                    f"- {data.iloc[1]['food_name']}: waste **{data.iloc[1]['total_waste_kg']:.1f} kg** "
                    f"| Kerugian **{_fmt_idr(data.iloc[1]['total_loss'])}**\n"
                    if len(data) > 1 else ""
                )
                + f"- Kerugian kumulatif 10 item: **{_fmt_idr(data['total_loss'].sum())}** "
                f"({data['total_loss'].sum() / stats['total_financial_loss'] * 100:.1f}% dari total)"
            ),
            "tindakan": (
                f"Kurangi volume produksi **{top['food_name']}** sebesar 15–20% dan pantau sell-through rate. "
                "Lakukan review harga, ukuran porsi, atau kelayakan item tetap ada di menu."
            ),
            "data": data,
        }

    else:
        # Fallback: ringkasan umum
        return {
            "judul": "Ringkasan Umum",
            "temuan": (
                f"Dataset yang difilter mencakup **{stats['n_records']} transaksi** dengan total "
                f"food waste **{stats['total_waste_kg']:,.1f} kg** dan waste rate "
                f"**{stats['waste_rate_pct']:.1f}%**."
            ),
            "bukti": (
                f"- Total Food Waste: **{stats['total_waste_kg']:,.1f} kg**\n"
                f"- Total Kerugian Finansial: **{_fmt_idr(stats['total_financial_loss'])}**\n"
                f"- Waste Rate: **{stats['waste_rate_pct']:.1f}%**\n"
                f"- Potensi Pemulihan: **{stats['total_recoverable_kg']:,.1f} kg**\n"
                f"- Jumlah Transaksi: **{stats['n_records']}**"
            ),
            "tindakan": (
                "Gunakan salah satu pertanyaan analisis yang tersedia atau ketik pertanyaan "
                "Anda untuk mendapatkan analisis mendalam beserta rekomendasi tindakan spesifik."
            ),
            "data": None,
        }
