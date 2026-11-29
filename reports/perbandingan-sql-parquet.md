# Perbandingan Jumlah Baris SQL dan Parquet

Laporan ini dihasilkan otomatis oleh `python pipeline.py`.

| Tabel | SQL (baris) | Parquet (baris) | Selisih | Status |
|---|---:|---:|---:|---|
| silver | 4216 | 4216 | 0 | COCOK |
| panel_provinsi_tahun | 608 | 608 | 0 | COCOK |
| panel_indikator_gold | 1444 | 1444 | 0 | COCOK |
| anomali_gold | 140 | 140 | 0 | COCOK |
| audit_snapshot_gold | 0 | 0 | 0 | COCOK |
| nasional_gold | 172 | 172 | 0 | COCOK |

Jumlah tabel diperiksa: 6
Tabel cocok: 6

Seluruh tabel yang diperiksa memiliki jumlah baris SQL dan Parquet yang sama.
