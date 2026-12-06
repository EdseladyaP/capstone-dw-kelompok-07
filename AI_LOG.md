# AI_LOG — Darderdor

Satu baris per pemakaian AI yang bermakna (ChatGPT, Claude, Copilot, Bravais, dan sejenisnya).
Ringkas dan jujur; transkrip penuh tidak diminta. Yang dinilai bukan "pakai AI atau tidak",
melainkan "mengerti atau tidak" — isi kolom terakhir dengan apa yang Anda ubah dari keluarannya.

| Tanggal | Siapa (NIM) | Alat | Untuk apa | Apa yang diubah dari keluarannya |
|---|---|---|---|---|
| 2026-11-12 | 124450078 | ChatGPT | Membantu memahami struktur repository, persiapan lingkungan kerja, dan pengunduhan dataset Kasus 07 | Menyesuaikan perintah dengan struktur repository lokal dan memeriksa kesesuaian berkas hasil unduhan dengan MANIFEST.csv |
| 2026-11-15 | 124450078 | ChatGPT | Membantu analisis profil data dan kelengkapan panel indikator pendidikan (Tugas 4 dan 6) | Memeriksa hasil analisis berdasarkan data aktual serta menyesuaikan klasifikasi missing value dengan kondisi indikator dan periode |
| 2026-11-18 | 124450078 | ChatGPT | Membantu identifikasi dan klasifikasi anomali pada data Silver (Tugas 7) | Memeriksa kembali hasil klasifikasi 140 anomali berdasarkan indikator dan mempertahankan nilai asli untuk keperluan audit |
| 2026-11-21 | 124450078 | ChatGPT | Membantu memahami hasil analisis dan menyiapkan dokumentasi keputusan wrangling untuk pekerjaan Sprint 2 | Menyesuaikan penjelasan dengan hasil pengolahan aktual dan memastikan keputusan yang ditulis sesuai bukti data |
| 2026-11-14 | 124450043 | chatgpt | Tugas #5 — profil seri pembanding SE.TER.ENRR | Draf awal menganggap semua baris WDI terisi; saya ubah agar membedakan baris_ada 66 vs nilai_ada 53, menolak rincian FE/MA dan dimensi provinsi, serta menetapkan irisan 2015–2023 (9 tahun) tanpa imputasi pada 41 periode kosong. |
| 2026-11-18 | 124450043 | deepseek | Tugas #5 — penandaan rincian sebanding dan tabel ketersediaan | Saya ganti penandaan "semua sebanding" menjadi bukti per rincian: hanya SE.TER.ENRR total ↔ var1443 yang YA, 11 rincian lain TIDAK; angka 66/53/9/41 saya cocokkan ke docs/tabel_ketersediaan_seri_pembanding.csv dan results/124450043/metrics.json. |
| 2026-11-18 | 124450043 | deepseek | Aturan validasi dasar Silver dan pengujian | Saya tetapkan rentang kasus (HLS 5–20, RLS 3–15, APK pada rentang persen yang sah), menambah uji baris rusak, dan menjalankan ulang pipeline; bukan memakai rentang generik dari keluaran AI. |
| 2026-11-21 | 124450043 | deepseek | Dokumentasi data dictionary Silver | Saya sesuaikan draf kamus data dengan kolom dan satuan yang benar-benar ada di src/common/skema.py dan data/silver/silver.parquet, bukan deskripsi umum. |
| 2026-11-29 | 124450043 | chatgpt | Tugas 24 — aturan Silver→Gold dan rekonsiliasi | Saya tambahkan 4 aturan keras dan menormalkan label Gold (Tidak ada→total, wilayah_id→wilayah_kode); draf awal membandingkan label mentah sehingga sel Gold dianggap tanpa pasangan. Saya juga menambah 5 uji negatif; hasil 20/20 LOLOS. |
| 2026-11-29 | 124450043 | chatgpt | Tugas 26 — review, merge, dan laporan Sprint 2 | Saya verifikasi diff/PR, hanya mempertahankan perubahan relevan, meregenerasi metrik agar tidak kembali ke angka Sprint 1, lalu menjalankan ulang pipeline dan 28 uji sebelum merge. |
| 2026-11-22 | 124450098 | ChatGPT | Pengerjaan Sprint 1 — memahami struktur repository, tugas, dan proses pengerjaan proyek | Saya memeriksa saran berdasarkan struktur repository dan menjalankan perintah sendiri untuk memastikan hasilnya sesuai dengan kondisi proyek. |
| 2026-11-22 | 124450098 | ChatGPT | Analisis hasil pengolahan data dan penyusunan metrik serta laporan kontribusi Sprint 1 | Saya mencocokkan hasil analisis dengan keluaran program dan menyesuaikan dokumentasi berdasarkan hasil yang benar-benar diperoleh. |
| 2026-11-29 | 124450098 | ChatGPT | Tugas #22 — pengembangan tabel Silver dan Gold menggunakan DuckDB | Saya memeriksa struktur tabel, primary key, foreign key, dan proses pemuatan SQL agar sesuai dengan skema serta kebutuhan pipeline. |
| 2026-11-29 | 124450098 | ChatGPT | Tugas #22 — validasi kesesuaian hasil SQL dan Parquet | Saya menjalankan validasi ulang dan memastikan keenam tabel yang dibandingkan memiliki jumlah baris yang sesuai, bukan hanya mengandalkan hasil yang diberikan AI. |
| 2026-11-29 | 124450098 | ChatGPT | Tugas #23 — rekonsiliasi nasional BPS APK Perguruan Tinggi (`var1443`) dengan WDI `SE.TER.ENRR` | Saya memeriksa periode yang beririsan, membedakan definisi kedua indikator, dan mempertahankan perbandingan sebagai rekonsiliasi, bukan menganggap kedua nilai harus sama. |
| 2026-11-29 | 124450098 | ChatGPT | Tugas #23 — pemeriksaan dan perbaikan metrik rekonsiliasi nasional | Saya memperjelas perbedaan jumlah pasangan seri dan jumlah periode yang beririsan, kemudian memeriksa kembali hasilnya. |
| 2026-12-06 | 124450098 | ChatGPT | Sprint 3 — audit repository, validasi Silver, Gold, manifest, dan log keputusan | Saya menjalankan perintah pemeriksaan sendiri, mencocokkan hasilnya dengan berkas keluaran, serta membedakan jumlah baris yang memiliki makna berbeda. |
| 2026-12-06 | 124450098 | ChatGPT | Sprint 3 — penyusunan laporan individu dan dokumentasi penggunaan AI | Saya menyesuaikan draf dengan kontribusi yang benar-benar dikerjakan, memeriksa bukti repository, dan mengunggah laporan melalui commit serta push Git. |
| 2026-11-03 | 124450095 | ChatGPT | Sprint 0 — persiapan repository dan lingkungan kerja | Saya menyesuaikan panduan dengan struktur repository, branch pribadi, dan lingkungan virtual proyek. |
| 2026-11-09 | 124450095 | Bravis | Sprint 1 — tugas ekstraksi data BPS dan WDI serta ROR | Saya menyesuaikan hasil keluaran dengan struktur data sumber, format CSV/JSON, dan kebutuhan pipeline proyek. |
| 2026-11-14 | 124450095 | ChatGPT | Sprint 1 — pengembangan reader BPS dan WDI | Saya menyesuaikan pembaca dengan format sumber dan memastikan informasi asal data tetap dipertahankan. |
| 2026-11-18 | 124450095 | DeepSeek | Sprint 1 — penanganan dan validasi data | Saya memeriksa aturan pengolahan berdasarkan karakteristik data dan hasil pengujian, bukan langsung menggunakan saran AI. |
| 2026-11-21 | 124450095 | ChatGPT | Sprint 1 — data lineage dan dokumentasi ekstraksi | Saya memastikan `_berkas_raw` dan `_sha256_raw` digunakan untuk melacak sumber serta integritas data. |
| 2026-11-24 | 124450095 | ChatGPT | Sprint 2 — pengembangan tabel nasional Gold | Saya menyesuaikan rancangan pengolahan dengan struktur Silver dan kebutuhan keluaran Gold proyek. |
| 2026-11-29 | 124450095 | ChatGPT | Sprint 2 — validasi Gold dan rekonsiliasi | Saya memeriksa aturan validasi serta mencocokkan hasil dengan data dan ketentuan kasus K07. |
| 2026-12-01 | 124450095 | ChatGPT | Sprint 3 — finalisasi repository dan dokumentasi | Saya menyesuaikan README, dokumentasi, dan `.gitignore` berdasarkan kondisi repository yang sebenarnya. |
| 2026-12-06 | 124450095 | ChatGPT | Sprint 3 — audit, reproduksibilitas, dan laporan individu | Saya mencocokkan hasil clean clone, pipeline, dan validasi dengan keluaran aktual sebelum merangkum hasil pekerjaan. |
AI_LOG — Darderdor

Satu baris per pemakaian AI yang bermakna.

Tanggal| Siapa (NIM)| Alat| Untuk apa| Apa yang diubah dari keluarannya
2026-11-20| 124450068| ChatGPT| Membantu memahami pengerjaan Sprint 1, proses ekstraksi data, pembentukan Silver, serta menjalankan pipeline menggunakan Python.| Menyesuaikan perintah dengan struktur folder repository, menjalankan pipeline, dan memeriksa hasil Silver sebanyak 4.216 baris, 6 seri, dan 39 wilayah.
2026-11-26| 124450068| ChatGPT| Membantu memperbaiki kode ekstraksi dan transformasi data Silver serta memahami kesalahan program Python.| Menyesuaikan implementasi kode dengan struktur proyek, memperbaiki bagian yang bermasalah, dan menguji ulang proses ekstraksi.
2026-11-28| 124450068| ChatGPT| Membantu pengerjaan Sprint 2, pengolahan arsip WDI, serta perbandingan performa Pandas dan DuckDB.| Menjalankan pengujian menggunakan dataset proyek, memeriksa hasil benchmark, dan menyesuaikan dokumentasi berdasarkan hasil aktual.
2026-11-29| 124450068| ChatGPT| Membantu memahami proses pengerjaan Gold, pemeriksaan panel indikator, validasi data, dan penyusunan metrics.json.| Menyesuaikan kode dan lokasi berkas dengan repository sendiri, memeriksa hasil Gold, serta mencocokkan isi metrics.json dengan hasil pipeline.
2026-11-30| 124450068| ChatGPT| Membantu menyelesaikan tugas Panel Gold, memeriksa kategori data kosong, serta memahami hasil validasi dan rekonsiliasi nasional.| Memeriksa keluaran program, menyesuaikan bagian yang perlu diperbaiki, dan menggunakan hasil aktual sebagai dasar laporan.
2026-12-01| 124450068| ChatGPT| Membantu memahami hasil akhir pengolahan data dan menyiapkan dokumentasi serta penjelasan kontribusi pengerjaan Capstone.| Menyederhanakan narasi, menyesuaikan penjelasan dengan hasil pekerjaan sendiri, dan memeriksa kesesuaian dokumentasi dengan artefak proyek.
2026-12-05| 124450068| ChatGPT| Membantu memahami analisis eksploratori data dan penyusunan interpretasi hasil analisis untuk tugas pendukung.| Menyesuaikan interpretasi dengan hasil pengolahan data dan menyusun kembali penjelasan menggunakan bahasa sendiri.
