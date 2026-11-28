"""
FoodRescue AI — Synthetic Dataset Generator
Menghasilkan 500 baris data sintetis food waste untuk restoran/kantin/kafe.
Random seed: 42 (reproducible)
"""

import numpy as np
import pandas as pd
import os

RANDOM_SEED = 42
N_RECORDS = 500

rng = np.random.default_rng(RANDOM_SEED)

OUTLETS = ["Restoran A", "Kantin B", "Kafe C", "Kantin D", "Restoran E"]

FOOD_CATEGORIES = {
    "Nasi & Biji-bijian": ["Nasi Putih", "Nasi Goreng", "Nasi Uduk", "Bubur Ayam"],
    "Lauk Hewani": ["Ayam Goreng", "Ikan Bakar", "Daging Sapi", "Telur Dadar", "Udang Goreng"],
    "Sayuran": ["Tumis Kangkung", "Cap Cay", "Sayur Asem", "Gado-Gado"],
    "Kue & Roti": ["Roti Tawar", "Donat", "Kue Lapis", "Croissant"],
    "Minuman": ["Jus Jeruk", "Es Teh", "Smoothie Buah", "Kopi Susu"],
    "Makanan Ringan": ["Gorengan", "Keripik", "Lumpia", "Martabak"],
}

WASTE_REASONS = [
    "Overproduction",
    "Kadaluarsa",
    "Kerusakan Penyimpanan",
    "Sisa Pelanggan",
    "Kesalahan Persiapan",
]

# Biaya per kg per kategori (IDR ribuan)
COST_PER_KG = {
    "Nasi & Biji-bijian": (8, 15),
    "Lauk Hewani": (40, 90),
    "Sayuran": (10, 25),
    "Kue & Roti": (20, 50),
    "Minuman": (15, 35),
    "Makanan Ringan": (18, 45),
}

# Rentang produksi per kg per kategori
PRODUCED_RANGE = {
    "Nasi & Biji-bijian": (20, 60),
    "Lauk Hewani": (10, 35),
    "Sayuran": (15, 40),
    "Kue & Roti": (8, 25),
    "Minuman": (20, 50),
    "Makanan Ringan": (10, 30),
}

# Waste rate rata-rata per reason
WASTE_REASON_RATE = {
    "Overproduction": (0.15, 0.35),
    "Kadaluarsa": (0.05, 0.20),
    "Kerusakan Penyimpanan": (0.03, 0.15),
    "Sisa Pelanggan": (0.10, 0.25),
    "Kesalahan Persiapan": (0.02, 0.12),
}


def generate_dataset(n: int = N_RECORDS) -> pd.DataFrame:
    records = []

    # Buat tanggal selama ~6 bulan (Januari–Juni 2024)
    start_date = pd.Timestamp("2024-01-01")
    end_date = pd.Timestamp("2024-06-30")
    date_range = pd.date_range(start_date, end_date, freq="D")
    dates = rng.choice(date_range, size=n)

    for i in range(n):
        record_id = f"FR-{i+1:04d}"
        date = pd.Timestamp(dates[i]).date()
        day_of_week = pd.Timestamp(dates[i]).dayofweek
        day_type = "Weekend" if day_of_week >= 5 else "Weekday"

        outlet = rng.choice(OUTLETS)

        category = rng.choice(list(FOOD_CATEGORIES.keys()))
        food_name = rng.choice(FOOD_CATEGORIES[category])

        prod_min, prod_max = PRODUCED_RANGE[category]
        produced_kg = round(float(rng.uniform(prod_min, prod_max)), 2)

        waste_reason = rng.choice(
            WASTE_REASONS,
            p=[0.35, 0.20, 0.15, 0.20, 0.10],
        )
        w_min, w_max = WASTE_REASON_RATE[waste_reason]
        waste_rate = float(rng.uniform(w_min, w_max))

        waste_kg = round(produced_kg * waste_rate, 2)
        sold_kg = round(produced_kg - waste_kg, 2)

        cost_min, cost_max = COST_PER_KG[category]
        cost_per_kg = round(float(rng.uniform(cost_min, cost_max)), 2)

        financial_loss = round(waste_kg * cost_per_kg, 2)

        # Recoverable: 60–85% dari waste (tidak melebihi waste_kg)
        recovery_rate = float(rng.uniform(0.60, 0.85))
        recoverable_kg = round(min(waste_kg * recovery_rate, waste_kg), 2)

        records.append({
            "record_id": record_id,
            "date": date,
            "outlet": outlet,
            "food_category": category,
            "food_name": food_name,
            "produced_kg": produced_kg,
            "sold_kg": sold_kg,
            "waste_kg": waste_kg,
            "waste_reason": waste_reason,
            "cost_per_kg": cost_per_kg,
            "financial_loss": financial_loss,
            "recoverable_kg": recoverable_kg,
            "day_type": day_type,
        })

    df = pd.DataFrame(records)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    return df


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    df = generate_dataset()
    df.to_csv("data/food_waste.csv", index=False)
    print(f"Dataset berhasil dibuat: {len(df)} baris -> data/food_waste.csv")
    print(df.head())
