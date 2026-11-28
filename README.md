# FoodRescue AI 🌿
**Food Waste Intelligence Dashboard**
*IBM SkillsBuild × Hacktiv8 Capstone Project*

---

## Screenshots

### Dashboard Utama — KPI & Tren Food Waste
![Dashboard KPI dan Tren Food Waste](docs/screenshot-01-dashboard.png)
> Tampilan dark mode: KPI cards (Total Waste, Kerugian Finansial, Waste Rate, Potensi Pemulihan), tren harian dengan moving average 7 hari, dan donut chart distribusi penyebab food waste. Filter sidebar aktif dengan semua outlet dan kategori dipilih.

### Visualisasi Outlet, Kategori & Top 10 Kerugian
![Bar Chart Outlet, Kategori, dan Top 10 Makanan](docs/screenshot-02-charts.png)
> Bar chart horizontal food waste per outlet dan per kategori makanan, diikuti Top 10 makanan dengan kerugian finansial terbesar. Ikan Bakar dan Daging Sapi (Lauk Hewani) mendominasi kerugian.

---

## Deskripsi

FoodRescue AI adalah aplikasi web berbasis **Streamlit** yang membantu pengelola restoran, kantin, dan kafe dalam:

- Memantau dan menganalisis **pemborosan makanan (food waste)**
- Menghitung **kerugian finansial** akibat food waste
- Mengidentifikasi **penyebab dan pola** pemborosan
- Mendapatkan **rekomendasi berbasis data** untuk pengurangan food waste

> ⚠️ **Catatan:** Dataset yang digunakan bersifat **sintetis** (simulasi) yang dibangkitkan secara terprogram dengan seed=42 untuk reprodusibilitas. Smart Analysis Agent menggunakan pendekatan **rule-based** (berbasis aturan), bukan LLM/AI generatif berbayar.

---

## Struktur Project

```
FoodRescue-AI/
├── app.py                  # Aplikasi Streamlit utama (dashboard)
├── generate_dataset.py     # Script generator dataset sintetis
├── agent.py                # Rule-based analysis agent
├── data/
│   └── food_waste.csv      # Dataset yang dihasilkan (500 baris)
├── docs/
│   ├── screenshot-01-dashboard.png   # Screenshot KPI & Tren
│   └── screenshot-02-charts.png      # Screenshot Outlet, Kategori & Top 10
├── requirements.txt        # Dependensi Python
├── README.md               # Dokumentasi ini
└── .gitignore
```

---

## Instalasi

### 1. Prasyarat
- Python 3.10 atau lebih baru
- pip

### 2. Clone atau buka folder project
```bash
cd FoodRescue-AI
```

### 3. (Opsional) Buat virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 4. Instal dependensi
```bash
pip install -r requirements.txt
```

### 5. Generate dataset
```bash
python generate_dataset.py
```
Perintah ini akan membuat file `data/food_waste.csv` berisi 500 baris data sintetis.

### 6. Jalankan aplikasi
```bash
python -m streamlit run app.py
```

Aplikasi akan terbuka otomatis di browser pada `http://localhost:8501`.

---

## Fitur Dashboard

### 📊 KPI Utama
| KPI | Deskripsi |
|-----|-----------|
| Total Food Waste | Jumlah total limbah makanan (kg) |
| Total Kerugian Finansial | Kerugian dalam ribuan IDR |
| Waste Rate | Persentase waste terhadap total produksi |
| Potensi Pemulihan | Estimasi kg yang masih bisa dipulihkan |

### 📈 Visualisasi
- **Line chart** tren harian food waste + moving average 7 hari
- **Bar chart** food waste per outlet
- **Bar chart** food waste per kategori makanan
- **Donut chart** distribusi penyebab food waste
- **Bar chart** top 10 makanan dengan kerugian finansial terbesar

### 🔍 Filter Interaktif
- Rentang tanggal
- Outlet (multi-select)
- Kategori makanan (multi-select)
- Penyebab waste (multi-select)

Semua KPI, grafik, dan tabel diperbarui secara otomatis sesuai filter.

### 🤖 Smart Analysis Agent
- **7 pertanyaan analisis** siap pakai
- Input pertanyaan bebas (teks)
- Tombol **Generate Insights** untuk rekomendasi komprehensif
- Rekomendasi berbasis prioritas (Tinggi / Sedang / Rendah)

---

## Arsitektur Sederhana

```
┌─────────────────────────────────────────────────────┐
│                     app.py                          │
│            (Streamlit Dashboard UI)                 │
│                                                     │
│  ┌──────────────┐    ┌────────────────────────────┐ │
│  │   Sidebar    │    │      Main Content          │ │
│  │   Filters    │───▶│  KPI │ Charts │ Table      │ │
│  └──────────────┘    └────────────────────────────┘ │
│                                │                    │
│                     ┌──────────▼──────────┐         │
│                     │      agent.py       │         │
│                     │  Rule-Based Agent   │         │
│                     └──────────▲──────────┘         │
│                                │                    │
└────────────────────────────────│────────────────────┘
                                 │
              ┌──────────────────▼──────────────────┐
              │        data/food_waste.csv           │
              │   (dihasilkan oleh generate_dataset) │
              └─────────────────────────────────────┘
```

---

## Dataset Sintetis

Dataset berisi 500 baris dengan kolom:

| Kolom | Tipe | Deskripsi |
|-------|------|-----------|
| `record_id` | string | ID unik transaksi (FR-0001 dst.) |
| `date` | date | Tanggal (Jan–Jun 2024) |
| `outlet` | string | Nama outlet (5 outlet) |
| `food_category` | string | Kategori makanan (6 kategori) |
| `food_name` | string | Nama spesifik makanan |
| `produced_kg` | float | Jumlah diproduksi (kg) |
| `sold_kg` | float | Jumlah terjual (kg) = produced − waste |
| `waste_kg` | float | Jumlah limbah (kg) |
| `waste_reason` | string | Penyebab pemborosan (5 jenis) |
| `cost_per_kg` | float | Biaya per kg (Rp ribuan) |
| `financial_loss` | float | Kerugian = waste_kg × cost_per_kg |
| `recoverable_kg` | float | Estimasi makanan yang bisa dipulihkan |
| `day_type` | string | Weekday / Weekend |

**Jaminan konsistensi data:**
- `waste_kg = produced_kg - sold_kg`
- `financial_loss = waste_kg × cost_per_kg`
- `recoverable_kg ≤ waste_kg`

---

## Keterbatasan Project

1. **Dataset sintetis** — data tidak mencerminkan kondisi operasional nyata; hanya untuk demonstrasi analitik.
2. **Agent rule-based** — tidak menggunakan NLP/AI generatif; pengenalan pertanyaan berbasis keyword matching sederhana.
3. **Tidak ada autentikasi** — aplikasi berjalan secara lokal tanpa sistem login.
4. **Satu file dataset** — tidak ada koneksi database; data dimuat dari CSV statis.
5. **Forecasting tidak tersedia** — aplikasi hanya melakukan analisis deskriptif, bukan prediktif.

---

## Teknologi yang Digunakan

| Library | Versi | Kegunaan |
|---------|-------|----------|
| Python | 3.10+ | Bahasa pemrograman utama |
| Streamlit | ≥1.32 | Framework dashboard web |
| Pandas | ≥2.1 | Manipulasi dan analisis data |
| NumPy | ≥1.26 | Komputasi numerik & random generation |
| Plotly | ≥5.19 | Visualisasi interaktif |

---

*Dibuat untuk IBM SkillsBuild × Hacktiv8 — Decision Support Systems Capstone Project*
