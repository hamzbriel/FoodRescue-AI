<!-- Arsitektur Prompt (Prompt Layering) -->

# FoodRescue AI — Capstone Project

## Layer 1 — Role & Context

Bertindaklah sebagai Senior Data Analyst dan Software Developer. Buat sebuah capstone project IBM SkillsBuild x Hacktiv8 bernama **FoodRescue AI: Food Waste Intelligence Dashboard**.

Project ini bertujuan membantu pengelola restoran, kantin, dan kafe dalam menganalisis pemborosan makanan, kerugian finansial, penyebab food waste, serta rekomendasi pengurangannya.

## Layer 2 — Task & Requirements

Bangun aplikasi web sederhana menggunakan Python, Streamlit, Pandas, NumPy, dan Plotly.

**1. Synthetic Dataset**

Buat script generator yang menghasilkan 500 baris dataset sintetis dalam format CSV dengan kolom:

record_id, date, outlet, food_category, food_name, produced_kg, sold_kg, waste_kg, waste_reason, cost_per_kg, financial_loss, recoverable_kg, dan day_type.

Gunakan data yang bervariasi, realistis, konsisten, dan reproducible dengan random seed 42. Pastikan nilai waste_kg sesuai dengan selisih produksi dan penjualan, financial_loss sesuai dengan berat limbah dikalikan biaya per kilogram, serta recoverable_kg tidak melebihi waste_kg.

**2. Interactive Dashboard**

Buat dashboard yang menampilkan:

- KPI: Total Food Waste, Total Financial Loss, Waste Rate, dan Potential Food Recovery.
- Line chart tren food waste berdasarkan waktu.
- Bar chart food waste berdasarkan outlet.
- Bar chart food waste berdasarkan kategori makanan.
- Donut chart penyebab food waste.
- Top 10 makanan dengan kerugian terbesar.
- Tabel dataset interaktif.
- Filter tanggal, outlet, kategori makanan, dan penyebab food waste.

Pastikan seluruh KPI, grafik, tabel, dan insight diperbarui berdasarkan filter.

**3. Smart Analysis Agent**

Buat agent sederhana berbasis aturan yang secara otomatis menganalisis dataset, mengidentifikasi penyebab pemborosan terbesar, outlet paling bermasalah, kategori makanan dengan limbah tertinggi, dan menghasilkan rekomendasi berdasarkan hasil analisis aktual.

Sediakan tombol Generate Insights dan pilihan pertanyaan analisis yang dapat digunakan pengguna. Agent harus memilih fungsi analisis yang relevan berdasarkan pertanyaan, menjalankan analisis, dan menampilkan hasil serta rekomendasi.

Tidak perlu menggunakan LLM API berbayar.

## Layer 3 — Constraints & Output

Gunakan desain dashboard yang modern, minimalis, profesional, responsif, dengan tema warna hijau, putih, dan abu-abu. Hindari desain yang berlebihan.

Gunakan Bahasa Indonesia untuk insight dan rekomendasi. Seluruh perhitungan dan visualisasi wajib berasal dari dataset yang dihasilkan, bukan angka hardcoded. Jelaskan bahwa dataset bersifat sintetis dan agent menggunakan pendekatan rule-based.

Buat struktur project sederhana yang terdiri dari:

- app.py
- generate_dataset.py
- agent.py
- data/food_waste.csv
- requirements.txt
- README.md
- .gitignore

Sertakan dokumentasi instalasi, cara menjalankan aplikasi, arsitektur sederhana, dan keterbatasan project pada README.md.

Langsung buat seluruh file dalam workspace saat ini, generate dataset, implementasikan dashboard, lakukan pengujian, dan perbaiki error yang ditemukan. Pastikan aplikasi dapat dijalankan menggunakan perintah python -m streamlit run app.py.

Jangan membuat fitur tambahan yang tidak diperlukan. Prioritaskan kesederhanaan, fungsionalitas, dan kualitas tampilan.

---

<!-- Iterasi Prompt -->

Lakukan targeted refinement pada Layer 2 — Task & Requirements.

Tingkatkan Smart Analysis Agent agar setiap insight memiliki tiga bagian: temuan utama, bukti numerik dari dataset, dan rekomendasi tindakan yang spesifik.

Urutkan rekomendasi berdasarkan besarnya kerugian finansial. Pastikan insight mengikuti filter dashboard yang sedang aktif.

Pertahankan struktur project, teknologi, dan desain yang sudah ada. Lakukan pengujian kembali setelah perubahan.