# AI_LOG — <Nama tim>

Satu baris per pemakaian AI yang bermakna (ChatGPT, Claude, Copilot, Bravais, dan sejenisnya).
Ringkas dan jujur; transkrip penuh tidak diminta. Yang dinilai bukan "pakai AI atau tidak",
melainkan "mengerti atau tidak" — isi kolom terakhir dengan apa yang Anda ubah dari keluarannya.

| Tanggal | Siapa (NIM) | Alat | Untuk apa | Apa yang diubah dari keluarannya |
|---|---|---|---|---|
| 2026-11-14 | 124450043 | chatgpt | Tugas #5 — profil seri pembanding SE.TER.ENRR | Draf awal menganggap semua baris WDI terisi; saya ubah agar membedakan baris_ada 66 vs nilai_ada 53, menolak rincian FE/MA dan dimensi provinsi, serta menetapkan irisan 2015–2023 (9 tahun) tanpa imputasi pada 41 periode kosong. |
| 2026-11-18 | 124450043 | deepseek | Tugas #5 — penandaan rincian sebanding dan tabel ketersediaan | Saya ganti penandaan "semua sebanding" menjadi bukti per rincian: hanya SE.TER.ENRR total ↔ var1443 yang YA, 11 rincian lain TIDAK; angka 66/53/9/41 saya cocokkan ke docs/tabel_ketersediaan_seri_pembanding.csv dan results/124450043/metrics.json. |
| 2026-11-18 | 124450043 | deepseek | Aturan validasi dasar Silver dan pengujian | Saya tetapkan rentang kasus (HLS 5–20, RLS 3–15, APK pada rentang persen yang sah), menambah uji baris rusak, dan menjalankan ulang pipeline; bukan memakai rentang generik dari keluaran AI. |
| 2026-11-21 | 124450043 | deepseek | Dokumentasi data dictionary Silver | Saya sesuaikan draf kamus data dengan kolom dan satuan yang benar-benar ada di src/common/skema.py dan data/silver/silver.parquet, bukan deskripsi umum. |
| 2026-11-29 | 124450043 | chatgpt | Tugas 24 — aturan Silver→Gold dan rekonsiliasi | Saya tambahkan 4 aturan keras dan menormalkan label Gold (Tidak ada→total, wilayah_id→wilayah_kode); draf awal membandingkan label mentah sehingga sel Gold dianggap tanpa pasangan. Saya juga menambah 5 uji negatif; hasil 20/20 LOLOS. |
| 2026-11-29 | 124450043 | chatgpt | Tugas 26 — review, merge, dan laporan Sprint 2 | Saya verifikasi diff/PR, hanya mempertahankan perubahan relevan, meregenerasi metrik agar tidak kembali ke angka Sprint 1, lalu menjalankan ulang pipeline dan 28 uji sebelum merge. |
