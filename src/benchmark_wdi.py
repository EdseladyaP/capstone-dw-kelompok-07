import json
import tarfile
import time
from pathlib import Path

import pandas as pd
import duckdb

FOLDER = Path("data/raw/wdi_arsip/2026-10-20/versi")
INDIKATOR = "SE.TER.ENRR"
HASIL = []


def baca_arsip(arsip):
    with tarfile.open(arsip, "r:gz") as tar:
        anggota = [
            x for x in tar.getmembers()
            if x.name.endswith(".json")
        ]

        for item in anggota:
            with tar.extractfile(item) as f:
                data = json.load(f)

            for baris in data["source"]["data"]:
                variabel = {
                    v["concept"]: v
                    for v in baris["variable"]
                }

                if (
                    variabel.get("Series", {}).get("id")
                    == INDIKATOR
                    and variabel.get("Country", {}).get("id")
                    == "IDN"
                ):
                    HASIL.append({
                        "versi": arsip.stem,
                        "tahun": variabel["Time"]["value"],
                        "nilai": baris["value"],
                    })


def main():
    arsip = sorted(FOLDER.glob("*.tar.gz"))

    print("Jumlah arsip:", len(arsip))

    mulai = time.perf_counter()

    HASIL.clear()
    for file in arsip:
        baca_arsip(file)

    waktu_pandas = time.perf_counter() - mulai

    df = pd.DataFrame(HASIL)

    print("\nHASIL PANDAS")
    print("Jumlah baris:", len(df))
    print("Nilai tersedia:", df["nilai"].notna().sum())
    print("Nilai kosong:", df["nilai"].isna().sum())
    print("Waktu:", round(waktu_pandas, 3), "detik")

    mulai = time.perf_counter()

    con = duckdb.connect()
    con.register("data_wdi", df)

    hasil_duckdb = con.execute("""
        SELECT
            COUNT(*) AS total_baris,
            COUNT(nilai) AS nilai_tersedia,
            COUNT(*) - COUNT(nilai) AS nilai_kosong
        FROM data_wdi
    """).fetchdf()

    waktu_duckdb = time.perf_counter() - mulai

    print("\nHASIL DUCKDB")
    print(hasil_duckdb.to_string(index=False))
    print("Waktu:", round(waktu_duckdb, 3), "detik")

    df.to_csv("results/benchmark_wdi.csv", index=False)

    print("\nFile tersimpan: results/benchmark_wdi.csv")


if __name__ == "__main__":
    main()
import json
import tarfile
import time
from pathlib import Path

import pandas as pd
import duckdb


# ==================================================
# 1. PENGATURAN
# ==================================================

FOLDER = Path("data/raw/wdi_arsip/2026-10-20/versi")
FOLDER_HASIL = Path("results")

INDIKATOR = "SE.TER.ENRR"
NEGARA = "IDN"


# ==================================================
# 2. MEMBACA ARSIP WDI
# ==================================================

def baca_arsip(arsip):
    hasil = []

    with tarfile.open(arsip, "r:gz") as tar:
        anggota = [
            item for item in tar.getmembers()
            if item.isfile() and item.name.endswith(".json")
        ]

        for item in anggota:
            file_json = tar.extractfile(item)

            if file_json is None:
                continue

            data = json.load(file_json)

            for baris in data["source"]["data"]:
                variabel = {
                    v["concept"]: v
                    for v in baris["variable"]
                }

                seri = variabel.get("Series", {}).get("id")
                negara = variabel.get("Country", {}).get("id")

                if seri == INDIKATOR and negara == NEGARA:
                    hasil.append({
                        "versi": arsip.stem,
                        "tahun": variabel.get("Time", {}).get("value"),
                        "nilai": baris.get("value")
                    })

    return hasil


# ==================================================
# 3. PROSES SELURUH 142 RILIS
# ==================================================

def main():

    arsip = sorted(FOLDER.glob("*.tar.gz"))

    print("=" * 50)
    print("BENCHMARK ARSIP WDI")
    print("=" * 50)

    print("Jumlah arsip ditemukan:", len(arsip))

    if len(arsip) != 142:
        print("PERINGATAN: Jumlah arsip tidak sama dengan 142.")

    if not arsip:
        print("Arsip tidak ditemukan. Periksa lokasi folder.")
        return

    seluruh_data = []

    mulai_baca = time.perf_counter()

    for nomor, file in enumerate(arsip, start=1):
        data = baca_arsip(file)
        seluruh_data.extend(data)

        if nomor % 20 == 0 or nomor == len(arsip):
            print(f"Memproses arsip: {nomor}/{len(arsip)}")

    waktu_baca = time.perf_counter() - mulai_baca

    df = pd.DataFrame(
        seluruh_data,
        columns=["versi", "tahun", "nilai"]
    )

    print("\nRINGKASAN DATA")
    print("Jumlah baris:", len(df))
    print("Nilai tersedia:", df["nilai"].notna().sum())
    print("Nilai kosong:", df["nilai"].isna().sum())
    print("Waktu membaca arsip:", round(waktu_baca, 3), "detik")


    # ==================================================
    # 4. PENGOLAHAN MENGGUNAKAN PANDAS
    # ==================================================

    mulai_pandas = time.perf_counter()

    hasil_pandas = (
        df.groupby("versi")
        .agg(
            total_baris=("nilai", "size"),
            nilai_tersedia=("nilai", "count"),
            nilai_kosong=("nilai", lambda x: x.isna().sum())
        )
        .reset_index()
        .sort_values("versi")
        .reset_index(drop=True)
    )

    waktu_pandas = time.perf_counter() - mulai_pandas


    # ==================================================
    # 5. PENGOLAHAN MENGGUNAKAN DUCKDB
    # ==================================================

    con = duckdb.connect()

    con.register("data_wdi", df)

    mulai_duckdb = time.perf_counter()

    hasil_duckdb = con.execute("""
        SELECT
            versi,
            COUNT(*) AS total_baris,
            COUNT(nilai) AS nilai_tersedia,
            COUNT(*) - COUNT(nilai) AS nilai_kosong
        FROM data_wdi
        GROUP BY versi
        ORDER BY versi
    """).fetchdf()

    waktu_duckdb = time.perf_counter() - mulai_duckdb


    # ==================================================
    # 6. MEMBANDINGKAN HASIL
    # ==================================================

    kolom = [
        "versi",
        "total_baris",
        "nilai_tersedia",
        "nilai_kosong"
    ]

    hasil_pandas = hasil_pandas[kolom]
    hasil_duckdb = hasil_duckdb[kolom]

    sama = (
        hasil_pandas.astype(str).equals(
            hasil_duckdb.astype(str)
        )
    )

    print("\nHASIL PANDAS")
    print(hasil_pandas.head(10).to_string(index=False))
    print("Waktu pandas:", round(waktu_pandas, 6), "detik")

    print("\nHASIL DUCKDB")
    print(hasil_duckdb.head(10).to_string(index=False))
    print("Waktu DuckDB:", round(waktu_duckdb, 6), "detik")

    print("\nHASIL PERBANDINGAN")
    print("Apakah hasil kedua metode sama?", sama)

    print("\nSELISIH WAKTU")
    print(
        "Pandas - DuckDB:",
        round(waktu_pandas - waktu_duckdb, 6),
        "detik"
    )


    # ==================================================
    # 7. MENYIMPAN HASIL
    # ==================================================

    FOLDER_HASIL.mkdir(parents=True, exist_ok=True)

    df.to_csv(
        FOLDER_HASIL / "wdi_142_rilis.csv",
        index=False
    )

    hasil_pandas.to_csv(
        FOLDER_HASIL / "benchmark_wdi_pandas.csv",
        index=False
    )

    hasil_duckdb.to_csv(
        FOLDER_HASIL / "benchmark_wdi_duckdb.csv",
        index=False
    )

    con.close()

    print("\nFILE BERHASIL DISIMPAN:")
    print("results/wdi_142_rilis.csv")
    print("results/benchmark_wdi_pandas.csv")
    print("results/benchmark_wdi_duckdb.csv")

    print("\nPROSES BENCHMARK SELESAI.")


# ==================================================
# 8. MENJALANKAN PROGRAM
# ==================================================

if __name__ == "__main__":
    main()
