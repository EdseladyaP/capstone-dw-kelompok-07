# Laporan tim — Tim Darderdor, kasus 07, Analisis Pendidikan Tinggi dan Lama Sekolah di Indonesia 

## Ringkasan

Proyek ini mengangkat Kasus 07, yaitu partisipasi pendidikan tinggi dan lama sekolah, yang termasuk dalam klaster Pendidikan dan berkaitan dengan Tujuan Pembangunan Berkelanjutan (SDG) 4. Pengolahan data berfokus pada lima seri utama dari Badan Pusat Statistik (BPS), yaitu Angka Partisipasi Kasar (APK) jenjang SD/SMP/SM, APK perguruan tinggi, partisipasi pendidikan dan pelatihan berdasarkan kelompok umur, Harapan Lama Sekolah (HLS), serta Rata-rata Lama Sekolah (RLS). Selain itu, digunakan indikator World Development Indicators (WDI) `SE.TER.ENRR` sebagai seri pembanding nasional. Temuan utama dari proses pengolahan adalah adanya ketidaklengkapan data pada beberapa wilayah dan periode, perubahan struktur wilayah akibat pemekaran provinsi, serta perbedaan definisi dan metode pengukuran antarindikator. Oleh karena itu, proses data wrangling dilakukan dengan mempertahankan nilai sumber, memberikan penanda pada data yang bermasalah, dan mencatat keputusan pengolahan agar hasilnya dapat ditelusuri serta direproduksi.

## Data dan lineage

### Data mentah dan pelacakan sumber

Pipeline menggunakan 15 berkas mentah yang tercatat dalam `data/raw/MANIFEST.csv`, terdiri dari 11 berkas BPS dan 4 berkas WDI. Berkas BPS mencakup format CSV dan JSON, sedangkan berkas WDI menggunakan format JSON. Total data mentah yang tercatat dalam hasil pengolahan adalah 24.726 baris.

Snapshot mentah yang digunakan berasal dari periode 17–20 Oktober 2026. Berkas mentah dipertahankan sebagai sumber bukti sebelum dilakukan transformasi ke Silver. Pemeriksaan manifest dilakukan dengan membandingkan hash setiap berkas terhadap nilai yang tercatat dalam `MANIFEST.csv`.

Setiap baris Silver membawa dua atribut lineage:

- `_berkas_raw`: jalur relatif berkas asal terhadap direktori `data/raw/`. Atribut ini diisi oleh pembaca ekstraksi sehingga setiap observasi dapat ditelusuri kembali ke berkas sumbernya.
- `_sha256_raw`: sidik hash SHA-256 isi berkas yang dihitung melalui fungsi `sha256_raw()` pada `src/common/manifest.py`. Nilainya dicocokkan dengan hash pada `MANIFEST.csv` untuk memeriksa konsistensi berkas sumber.

Dengan demikian, lineage tidak hanya menunjukkan nama berkas, tetapi juga memungkinkan pemeriksaan apakah isi berkas yang digunakan sesuai dengan snapshot yang tercatat. Kunci baris Silver turut memasukkan `_berkas_raw` agar observasi dari berkas sumber berbeda tetap dapat dibedakan.

Pemeriksaan manifest terhadap 15 berkas menghasilkan status LOLOS tanpa berkas yang tidak cocok. Pipeline dijalankan menggunakan berkas yang sudah tersedia di repositori, sehingga reproduksi tidak bergantung pada penarikan API baru.

### Penyimpanan SQL untuk Silver dan Gold

Penyimpanan analitis menggunakan DuckDB. DDL berada di `src/gold/silver.sql`, sedangkan proses pemuatan dan pemeriksaan jumlah baris berada di `src/gold/muat_sql.py`. Pemuatan tersebut terintegrasi dengan tahap Gold pada `pipeline.py`, sehingga database dapat dibangun kembali ketika pipeline dijalankan.

Tabel yang dibuat meliputi `seri`, `silver`, `panel_provinsi_tahun`, `panel_indikator_gold`, `anomali_gold`, `audit_snapshot_gold`, `nasional`, `nasional_gold`, dan `pasangan_rekonsiliasi`. Tabel menggunakan tipe data kolom yang ditentukan secara eksplisit, primary key, serta relasi foreign key untuk menghubungkan data seri.

Hasil pengolahan menghasilkan:

| Keluaran | Jumlah baris |
|---|---:|
| Silver | 4.216 |
| Panel provinsi per tahun | 608 |
| Detail indikator Gold | 1.444 |
| Klasifikasi anomali Gold | 140 |
| Audit snapshot Gold | 0 |
| Tabel nasional Gold | 172 |
| Rekonsiliasi nasional Parquet | 82 |

Jumlah tersebut merupakan keluaran dari tabel yang berbeda dan tidak dijumlahkan sebagai jumlah baris unik karena sebagian keluaran merupakan turunan atau representasi dari data yang sama. Tabel `audit_snapshot_gold` memiliki 0 baris pada hasil ini karena tidak terdapat baris audit snapshot yang dihasilkan.

Hasil enam tabel yang memiliki pasangan berkas Parquet telah dibandingkan langsung antara DuckDB dan Parquet. Seluruh pasangan menunjukkan jumlah baris yang sesuai.

Berkas database dibangun di `data/gold/gudang.duckdb` dan dapat direproduksi melalui `python pipeline.py`. DDL dan kode pembentukannya tetap disimpan di repositori.

### Alasan pemilihan DuckDB dibandingkan penyimpanan JSON

JSON merupakan format dokumen yang sesuai untuk menyimpan data mentah, terutama ketika struktur sumber berbeda-beda atau memiliki objek dan atribut bersarang. JSON mempertahankan bentuk data dari sumber dan berguna sebagai arsip serta bukti ekstraksi. Namun, untuk analisis lintas seri, wilayah, periode, dan sumber, data perlu dibaca, ditransformasikan, dan diperiksa dengan struktur kolom yang konsisten.

DuckDB dipilih untuk lapisan analitis Silver dan Gold karena mendukung tabel relasional dengan tipe data eksplisit, primary key, foreign key, dan constraint. SQL memudahkan proses filter, join, agregasi, serta pemeriksaan kualitas dan jumlah baris. DuckDB juga dapat bekerja secara embedded tanpa memerlukan server database terpisah dan mendukung pembacaan maupun analisis Parquet secara langsung.

Dengan demikian, JSON tetap digunakan untuk mempertahankan data mentah, sedangkan DuckDB digunakan untuk menyimpan dan mengolah data terstruktur. Keduanya memiliki fungsi berbeda dan saling melengkapi dalam pipeline data.

## Masalah data dan penanganannya

Berbagai masalah ditemukan selama proses profiling, ekstraksi, dan transformasi data. Penanganannya dilakukan berdasarkan karakteristik indikator, definisi sumber, dan hasil pemeriksaan kualitas. Keputusan yang diambil dicatat dalam `log-keputusan.csv`.

| Masalah | Bukti di data mentah/Silver | Keputusan | Baris/sel terdampak | Alternatif yang ditolak | Sumber angka dan log |
|---|---|---|---:|---|---|
| Perbedaan kode SDG pada seri APK | `var303` hanya mencakup SD/SMP/SM, sedangkan `var1443` merupakan APK perguruan tinggi | `var303` dipetakan ke SDG 4.1; APK perguruan tinggi dipisahkan pada `var1443` | 2.376 baris `var303` | Menerima kode katalog yang sama untuk kedua seri | `docs/seri.csv`; K-018, K-031, K-032, K-036 |
| Satuan APK kosong dan nilai di atas 100 | Satuan sumber tidak tercantum, sementara nilai APK dapat melebihi 100 | Menggunakan satuan `persen_apk` dengan rentang validasi 0–250 | 2.822 baris | Menggunakan satuan persen dengan batas 0–100 | Silver `satuan`; K-021, K-023, K-024 |
| Satuan RLS kosong | `var1429` memiliki nilai dalam satuan tahun | Menggunakan satuan `tahun` dengan rentang 0–25 | 393 baris | Membiarkan satuan tidak terdefinisi | Silver `seri_kode=var1429`; K-022, K-033 |
| Berkas HLS memuat kabupaten/kota | Terdapat 8.732 baris dalam berkas sumber HLS | Penyaringan dilakukan di Silver; mempertahankan provinsi dan Indonesia | 8.167 baris dikeluarkan, 565 dipertahankan | Memasukkan kabupaten/kota ke panel provinsi | K-003, K-021 |
| Kelompok umur `var2685` saling tumpang tindih | Empat kelompok umur tersedia dan tidak dapat dijumlahkan sebagai kelompok yang terpisah | Setiap rincian umur dipertahankan secara terpisah tanpa membuat total buatan | 436 baris | Menjumlahkan kelompok umur yang saling mencakup | Silver `rincian`; K-019 |
| Celah panel provinsi dan periode | Grid 38 provinsi menghasilkan 4.180 sel | Membedakan `belum_ada`, `batas_lama`, dan `missing`; tidak melakukan imputasi tanpa dasar | 454 sel kosong | Mengisi nol, menginterpolasi, atau memecah angka induk | `reports/grid-sel-kosong.csv`; K-001, K-008–K-013, K-028 |
| Data Aceh tahun 2005 tidak tersedia pada tiga jenjang APK | Provinsi sudah ada tetapi tidak memiliki nilai pada periode tersebut | Diberi kategori `missing` dan tidak diisi | 3 sel | Interpolasi atau menganggap data tidak diterbitkan tanpa bukti | `reports/grid-sel-kosong.csv`; K-013 |
| Calon anomali dan outlier | Ditemukan nilai ekstrem berdasarkan IQR, perubahan, dan perbedaan struktural | Nilai asli dipertahankan dan diberikan penanda anomali | 367 calon anomali, termasuk 262 outlier dan 82 perbedaan struktural | Mengubah nilai secara otomatis atau menggunakan z-score sebagai satu-satunya dasar | `reports/anomali.csv`; K-004 |
| Patahan definisi pada `var303` | Catatan sumber menyatakan mulai 2007 terdapat cakupan Paket A/B/C | Diberi penanda `PATAHAN_DEFINISI` dan tidak dibandingkan langsung lintas perubahan definisi | 1 perubahan definisi; 9 calon anomali patahan seri | Menganggap seluruh periode memiliki definisi yang sama | `src/konfigurasi.py`; K-012, K-014 |
| Judul HLS `[Metode Baru]` | Seluruh data HLS yang diperiksa berada pada periode 2010–2025 | Tidak dianggap sebagai patahan seri karena tidak ditemukan bukti perubahan metode dalam rentang tersebut | 0 baris diubah | Menetapkan patahan hanya berdasarkan judul | K-015 |
| Patahan wilayah akibat pemekaran | Terdapat perubahan struktur wilayah, termasuk pemekaran Papua, Papua Barat, dan Kalimantan Timur | Diberi penanda `patahan_wilayah`; angka provinsi induk tidak dibandingkan langsung lintas pemekaran | 27 peristiwa, 14 masuk calon anomali | Menganggapnya sebagai outlier biasa atau memecah angka induk | `reports/angka.json`; K-011, K-028 |
| Revisi atau duplikasi antar-snapshot | Ditemukan satu snapshot BPS bertanggal 2026-10-17 dalam paket yang diperiksa | Format CSV dan JSON diperlakukan sebagai format berbeda dari snapshot yang sama; nilai tidak dihapus hanya karena format berbeda | 0 snapshot berbeda dan 0 snapshot ganda | Menghapus salah satu format sebagai duplikasi snapshot | `reports/angka.json`; K-016, K-017 |
| Nilai WDI kosong | Terdapat 66 baris terpilih untuk `SE.TER.ENRR`, 13 di antaranya memiliki nilai null | Nilai null tidak dimasukkan ke Silver; 53 nilai valid dipertahankan | 13 baris null dikeluarkan | Mengisi nilai null dengan nol atau imputasi | `reports/angka.json`; K-020 |
| Koreksi katalog satuan dan SDG | Beberapa metadata katalog tidak sesuai dengan karakteristik indikator | Pemetaan satuan dan SDG diperiksa berdasarkan definisi seri dan catatan keputusan | 4 entri katalog; 3.162 baris koreksi satuan dan 2.376 baris koreksi SDG | Mengikuti katalog tanpa pemeriksaan definisi | `docs/seri.csv`; K-018, K-021, K-036 |

Catatan interpretasi angka:

- Total 3.162 baris koreksi satuan terdiri dari 2.376 baris `var303`, 393 baris `var1443`, dan 393 baris `var1429`. Sebanyak 53 baris WDI sudah memiliki satuan `persen_apk` berdasarkan informasi pada nama indikator.
- Sebanyak 367 merupakan calon anomali yang diperiksa, sedangkan 140 baris merupakan keluaran klasifikasi anomali Gold. Kedua angka tersebut berasal dari tahapan dan keluaran yang berbeda.
- Sebanyak 454 sel kosong pada grid terdiri dari 402 `belum_ada`, 49 `batas_lama`, dan 3 `missing`. Tidak ditemukan sel `tidak_diterbitkan`.
- Tidak ditemukan galat input yang perlu dikoreksi secara otomatis (`galat_input=0`).
- Pemetaan kode SDG untuk indikator pembanding WDI perlu dibaca bersama catatan keputusan dan konfigurasi seri karena terdapat riwayat perubahan pemetaan. Metadata sumber WDI sendiri tidak mencantumkan kode indikator SDG spesifik secara langsung.

### Cara menarik ulang angka

Angka-angka utama pada tabel dapat diperiksa kembali menggunakan berkas Silver, laporan hasil pipeline, dan log keputusan.

```bash
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
```

Contoh pemeriksaan menggunakan Python:

```python
import csv
import json
import pandas as pd

s = pd.read_parquet("data/silver/silver.parquet")
g = pd.read_csv("reports/grid-sel-kosong.csv")
a = pd.read_csv("reports/anomali.csv")

with open("reports/angka.json", encoding="utf-8") as f:
    k = json.load(f)

with open("log-keputusan.csv", encoding="utf-8-sig") as f:
    log = list(csv.DictReader(f))

assert len(s) == 4216
assert s.seri_kode.nunique() == 6
assert (s.seri_kode == "var303").sum() == 2376
assert (s.satuan == "persen_apk").sum() == 2822
assert (s.seri_kode == "var417").sum() == 565
assert (s.seri_kode == "var2685").sum() == 436

assert len(g) == 454
assert len(a) == 367

assert k["galat_input"] == 0
assert k["patahan_wilayah"] == 27
assert k["baris_koreksi_satuan"] == 3162
assert k["baris_koreksi_sdg"] == 2376

assert {r["id"] for r in log} >= {
    "K-018", "K-019", "K-020", "K-021", "K-036"
}

print("Pemeriksaan angka utama selesai.")
```

## Integrasi dan rekonsiliasi

Integrasi dilakukan dengan menggabungkan data dari BPS dan WDI sesuai dengan karakteristik indikator, periode, serta tingkat wilayahnya. Lima seri utama BPS dipertahankan sebagai seri utama, sedangkan indikator WDI `SE.TER.ENRR` digunakan sebagai pembanding nasional untuk APK perguruan tinggi (`var1443`).

Pasangan utama yang digunakan adalah:

| Komponen | Seri BPS | Seri WDI |
|---|---|---|
| Kode indikator | `var1443` | `SE.TER.ENRR` |
| Nama | APK Perguruan Tinggi | School enrollment, tertiary (% gross) |
| Tingkat wilayah | Nasional | Nasional (Indonesia/IDN) |
| Periode yang beririsan | 2015–2023 | 2015–2023 |
| Jumlah periode | 9 tahun | 9 tahun |

Kedua indikator dapat dibandingkan sebagai konteks karena sama-sama berkaitan dengan partisipasi pendidikan tinggi. Namun, keduanya tidak dianggap identik. BPS menggunakan kelompok umur acuan 19–23 tahun, sedangkan WDI menggunakan kelompok umur resmi jenjang tersier berdasarkan definisi UNESCO. Metode pengumpulan datanya juga berbeda, yaitu data BPS melalui Susenas dan data WDI melalui sumber UNESCO UIS.

Hasil rekonsiliasi menghasilkan sembilan periode yang beririsan. Median selisih BPS terhadap WDI sebesar -7,199 poin persentase. Nilai tersebut menunjukkan bahwa nilai BPS pada periode yang dibandingkan secara umum lebih rendah daripada nilai WDI berdasarkan perhitungan selisih yang digunakan. Perbedaan ini tidak langsung dianggap sebagai kesalahan karena terdapat perbedaan definisi kelompok umur acuan dan metode pengumpulan data.

Ringkasan hasil rekonsiliasi:

| Ukuran | Hasil |
|---|---:|
| Pasangan seri utama dan pembanding | 1 |
| Seri yang dibandingkan | 2 |
| Periode beririsan | 9 |
| Periode tanpa pasangan | 46 |
| Periode tanpa pembanding | 27 |
| Median selisih BPS–WDI | -7,199 poin persentase |
| Baris keluaran rekonsiliasi | 82 |

Dari hasil tersebut, 9 periode berpasangan dipertahankan sebagai dasar perbandingan. Periode yang tidak memiliki pasangan atau pembanding tidak diisi dengan nilai buatan. Hal ini dilakukan agar integrasi tidak menghasilkan perbandingan yang tidak didukung oleh ketersediaan data.

Selain pasangan utama tersebut, HLS (`var417`) dan RLS (`var1429`) digunakan sebagai konteks yang saling melengkapi, bukan sebagai pasangan untuk menghitung selisih. HLS menggambarkan perkiraan lama sekolah yang diharapkan bagi anak usia 7 tahun, sedangkan RLS menggambarkan rata-rata lama sekolah penduduk usia 15 tahun ke atas.

Keluaran rekonsiliasi tersedia pada:

- `data/gold/rekonsiliasi_nasional.parquet`
- `reports/rekonsiliasi-nasional.csv`
- `reports/rekonsiliasi-nasional.md`

## Validasi dan reproduksibilitas

### Validasi kualitas data

Validasi dilakukan untuk memastikan bahwa data yang dihasilkan pada tahap Silver dan Gold memenuhi aturan kualitas serta konsisten dengan struktur yang telah ditentukan. Pemeriksaan mencakup kelengkapan kolom, tipe data, satuan, rentang nilai, kunci unik, wilayah, dan keterlacakan data.

Hasil pemeriksaan utama:

| Pemeriksaan | Hasil |
|---|---|
| Validasi skema Silver | LOLOS |
| Jumlah baris Silver | 4.216 |
| Jumlah seri | 6 |
| Jumlah wilayah | 39 (38 provinsi dan Indonesia) |
| Berkas sumber yang tercakup | 6 |
| Pemeriksaan manifest | 15 dari 15 berkas cocok |
| Berkas manifest yang tidak cocok | 0 |
| Galat input | 0 |
| Validasi jumlah baris SQL dan Parquet | 6 dari 6 tabel sesuai |

Validasi skema Silver dilakukan menggunakan perintah:

```bash
python -m src.common.skema data/silver/silver.parquet
```

Hasilnya menunjukkan bahwa 4.216 baris, 6 seri, dan 39 wilayah berhasil melewati pemeriksaan skema.

Pemeriksaan manifest dilakukan dengan menjalankan:

```bash
python -c "from src.common.manifest import periksa; jumlah, salah = periksa(); print('Jumlah berkas diperiksa:', jumlah); print('Berkas tidak cocok:', salah); print('Status:', 'LOLOS' if not salah else 'GAGAL')"
```

Hasil pemeriksaan menunjukkan 15 berkas diperiksa, tidak terdapat berkas yang tidak cocok, dan status LOLOS.

Perbandingan SQL dan Parquet dilakukan pada enam tabel, yaitu:

| Tabel | DuckDB | Parquet | Status |
|---|---:|---:|---|
| Silver | 4.216 | 4.216 | Sesuai |
| Panel provinsi per tahun | 608 | 608 | Sesuai |
| Panel indikator Gold | 1.444 | 1.444 | Sesuai |
| Anomali Gold | 140 | 140 | Sesuai |
| Audit snapshot Gold | 0 | 0 | Sesuai |
| Nasional Gold | 172 | 172 | Sesuai |

Seluruh tabel menunjukkan kesesuaian jumlah baris antara DuckDB dan Parquet. Hasil pemeriksaan didokumentasikan pada `reports/perbandingan-sql-parquet.md`.

Pengujian validasi Gold juga dikembangkan untuk memeriksa keterkaitan antara data Silver dan Gold, termasuk pemeriksaan kunci, satuan, nilai, dan kategori rekonsiliasi. Berdasarkan laporan pengujian anggota tim, terdapat 20 aturan validasi yang dinyatakan lolos dan 28 pengujian otomatis berhasil dijalankan.

### Reproduksibilitas pipeline

Pipeline dapat dijalankan kembali dari repositori dengan langkah berikut:

```bash
git clone <url-repository-tim>
cd <nama-repository>

python -m venv .venv
```

Aktivasi virtual environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# Linux atau macOS
source .venv/bin/activate
```

Instalasi dependensi:

```bash
pip install -r requirements.txt
```

Pengunduhan data dan eksekusi pipeline:

```bash
python unduh_data.py --kasus 7
python pipeline.py
```

Pemeriksaan skema Silver:

```bash
python -m src.common.skema data/silver/silver.parquet
```

Proses tersebut menjalankan tahapan pengolahan dari data mentah menuju Silver dan Gold, termasuk validasi dan pembentukan keluaran laporan.

Waktu eksekusi pipeline dari kondisi awal belum dicatat sebagai hasil pengukuran formal. Pengujian clean clone dan reproduksibilitas pipeline juga perlu dibedakan dari pengujian ulang pada direktori kerja yang sudah memiliki berkas keluaran.

### Keterbatasan

Beberapa keterbatasan yang masih ditemukan dalam proyek ini adalah:

1. Data pembanding WDI `SE.TER.ENRR` memiliki keterbatasan periode dan tidak tersedia pada seluruh tahun pengamatan BPS.
2. Perbedaan kelompok umur acuan dan metode pengumpulan data menyebabkan indikator BPS dan WDI tidak dapat dianggap sepenuhnya identik.
3. Agregasi nilai provinsi menjadi nilai nasional tidak dilakukan karena paket data tidak menyediakan bobot penduduk yang sesuai dengan definisi setiap indikator.
4. Perubahan struktur wilayah akibat pemekaran provinsi membatasi perbandingan langsung beberapa provinsi induk antarperiode.
5. Beberapa sel kosong tetap dipertahankan karena tidak terdapat dasar yang cukup untuk melakukan imputasi.
6. Perbandingan SQL dan Parquet yang dilakukan berfokus pada kesesuaian jumlah baris. Pengujian ini bukan benchmark performa antara Pandas, DuckDB, dan Dask.

## Pembagian kerja

Pembagian kerja dilakukan berdasarkan komponen utama dan tugas sampingan masing-masing anggota. Setiap anggota berkontribusi sesuai tanggung jawabnya dalam proses pengolahan, analisis, validasi, dokumentasi, dan integrasi hasil proyek.

| Anggota | NIM | Komponen | Tugas sampingan | Bagian laporan yang ditulis |
|---|---|---|---|---|
| Difanya Husakina | 124450043 | Validasi dan dokumentasi | Integrator | Profiling seri pembanding, aturan validasi Silver dan Gold, hasil pengujian, serta dokumentasi validasi |
| Gustin H. Tampubolon | 124450068 | Transformasi dan panel | Analis Utama | Analisis transformasi Silver ke Gold, pembentukan panel data, interpretasi hasil pengolahan, serta evaluasi kualitas dan konsistensi data |
| Vannisa Ramadhani | 124450078 | Profil dan pembersihan | Penjaga Data & Evaluasi | Profiling data, penanganan missing value, klasifikasi anomali, dan evaluasi kualitas data |
| Della Ainisa Fitri | 124450095 | Ekstraksi dan lineage | Reproduksi & Demo | Data dan lineage, proses ekstraksi, pembaca CSV/JSON, serta bukti reproduksibilitas pipeline |
| Edsel Adya Pradipta | 124450098 | Integrasi, penyimpanan, dan skala | Koordinator | Pengembangan tabel Silver dan Gold, penyimpanan DuckDB, validasi SQL-Parquet, serta integrasi dan rekonsiliasi nasional BPS-WDI |

Pembagian penulisan laporan disesuaikan dengan komponen dan pekerjaan yang dilakukan masing-masing anggota. Hasil akhir merupakan gabungan dari kontribusi seluruh anggota kelompok yang saling mendukung dalam penyelesaian proyek Kasus 07.
