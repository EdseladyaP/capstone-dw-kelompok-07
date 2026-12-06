# K07 â€“ Partisipasi Pendidikan Tinggi dan Lama Sekolah

**Capstone Data Wrangling â€“ Program Studi Sains Data ITERA**
**Kelompok 07 | Klaster B: Pendidikan | Tujuan SDG 4**

## 1. Ikhtisar Proyek

Proyek ini mengolah data partisipasi pendidikan tinggi dan indikator lama sekolah di Indonesia. Data berasal dari Badan Pusat Statistik (BPS) sebagai sumber utama tingkat provinsi dan World Bank melalui World Development Indicators (WDI) sebagai sumber pembanding nasional.

Tujuan pengolahan adalah membangun pipeline data wrangling yang dapat direproduksi, mulai dari ekstraksi data mentah (Bronze), pembentukan data terstruktur (Silver), integrasi dan penyusunan data analisis (Gold), hingga validasi dan dokumentasi lineage.

Proyek juga mengidentifikasi anomali, perubahan definisi indikator, perubahan wilayah administratif, serta perbedaan karakteristik data antarsumber tanpa mengubah nilai yang tidak terbukti sebagai kesalahan input.

## 2. Pertanyaan Penelitian

1. Bagaimana perkembangan indikator partisipasi pendidikan tinggi dan lama sekolah di Indonesia berdasarkan data tingkat provinsi?
2. Bagaimana perbedaan karakteristik dan ketersediaan data antarseri BPS dan pembanding nasional WDI?
3. Bagaimana perubahan definisi indikator, pemekaran wilayah, dan nilai yang hilang memengaruhi keterbandingan data antarperiode?
4. Bagaimana membangun dataset yang memiliki struktur konsisten, validasi, dan lineage sehingga dapat direproduksi?

## 3. Sumber dan Cakupan Data

### 3.1 Data utama BPS

Data utama mencakup lima seri tingkat provinsi:

| Kode seri | Kode SDG pada katalog awal | Periode |
|---|---|---|
| `var303` | 4.3.1 | 2003â€“2025 |
| `var1443` | 4.3.1 | 2015â€“2025 |
| `var2685` | 4.3.1 | 2022â€“2024 |
| `var417` | Belum dipetakan | 2010â€“2025 |
| `var1429` | Belum dipetakan | 2015â€“2025 |

### 3.2 Data pembanding World Bank

| Sumber | Kode seri | Periode |
|---|---|---|
| World Bank WDI | `SE.TER.ENRR` | 1970â€“2023 |

Data WDI digunakan sebagai pembanding nasional. Perbedaan definisi, metode pengukuran, cakupan wilayah, dan periode harus diperhatikan ketika melakukan rekonsiliasi.

Data mentah berasal dari snapshot yang diunduh pada 17â€“20 Oktober 2026.

## 4. Alur Pengolahan Data

Pipeline proyek disusun melalui tahapan berikut:

1. **Bronze â€“ Ekstraksi:** membaca data mentah dari berbagai format dan mempertahankan identitas berkas sumber.
2. **Silver â€“ Pembersihan dan standardisasi:** menyeragamkan nama kolom, tipe data, periode, wilayah, satuan, dan informasi lineage.
3. **Gold â€“ Transformasi dan integrasi:** membentuk panel analisis, mengintegrasikan seri pembanding, serta menyusun tabel nasional.
4. **SQL â€“ Penyimpanan:** mendukung penyimpanan dan pengolahan data terstruktur sesuai komponen proyek.
5. **Rekonsiliasi:** memeriksa perbedaan seri utama dan pembanding serta mendokumentasikan penyebabnya.
6. **Validasi:** memeriksa konsistensi skema dan hasil pengolahan.

## 5. Hasil Pengolahan dan Temuan

### 5.1 Hasil Silver

Hasil pipeline menghasilkan:

- 4.216 baris data Silver.
- 6 seri data.
- 39 kode wilayah yang tercakup dalam data.
- 6 berkas sumber pada hasil pemeriksaan skema.

Pemeriksaan skema Silver dinyatakan **LOLOS**.

### 5.2 Kelengkapan Panel

Pembentukan grid wilayah dan periode menghasilkan 454 sel yang tidak terisi, dengan rincian:

| Kategori | Jumlah |
|---|---:|
| `belum_ada` | 402 |
| `batas_lama` | 49 |
| `missing` | 3 |
| **Total** | **454** |

Sel kosong tidak otomatis dianggap sebagai kesalahan data karena dapat berkaitan dengan batas ketersediaan seri dan cakupan periode.

### 5.3 Anomali dan Perubahan Struktural

Terdapat 367 calon anomali:

| Kategori | Jumlah |
|---|---:|
| `outlier` | 262 |
| `perbedaan_struktural` | 82 |
| `patahan_wilayah` | 14 |
| `patahan_seri` | 9 |
| **Total** | **367** |

Calon anomali ditandai untuk pemeriksaan lebih lanjut. Nilai tidak diubah karena tidak ditemukan bukti yang cukup bahwa nilai tersebut merupakan kesalahan input. Jumlah galat input yang dikoreksi adalah 0.

### 5.4 Perubahan Definisi dan Wilayah

Beberapa hal penting yang didokumentasikan:

- Terdapat satu pergantian definisi pada seri `var303` mulai 2007.
- Judul HLS `[Metode Baru]` pada periode 2010â€“2025 tidak diperlakukan sebagai patahan seri.
- Terdapat 27 peristiwa patahan wilayah akibat pemekaran.
- Data provinsi perlu diinterpretasikan dengan mempertimbangkan perubahan susunan wilayah administratif.

### 5.5 Integrasi Data WDI dan Koreksi Katalog

Hasil pemeriksaan mencatat:

- 13 baris WDI dengan `value: null` dikeluarkan.
- 53 baris WDI masuk ke Silver.
- Terdapat 4 entri koreksi katalog.
- Terdapat 3.162 koreksi satuan dan 2.376 koreksi kode SDG berdasarkan pemeriksaan terhadap berkas mentah.

Koreksi metadata dilakukan berdasarkan bukti dari sumber data, bukan semata-mata mengikuti katalog awal.

## 6. Struktur Repository

```text
capstone-data-wrangling/
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ raw/
â”‚   â”œâ”€â”€ silver/
â”‚   â”œâ”€â”€ gold/
â”‚   â”œâ”€â”€ kasus.json
â”‚   â””â”€â”€ KASUS.md
â”œâ”€â”€ docs/
â”‚   â”œâ”€â”€ data-dictionary.md
â”‚   â”œâ”€â”€ gold-dictionary.md
â”‚   â””â”€â”€ seri.csv
â”œâ”€â”€ reports/
â”‚   â”œâ”€â”€ tim.md
â”‚   â”œâ”€â”€ validasi.md
â”‚   â”œâ”€â”€ angka.json
â”‚   â”œâ”€â”€ anomali.csv
â”‚   â”œâ”€â”€ grid-sel-kosong.csv
â”‚   â””â”€â”€ laporan pendukung lainnya
â”œâ”€â”€ results/
â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ common/
â”‚   â”œâ”€â”€ ekstraksi/
â”‚   â”œâ”€â”€ silver/
â”‚   â”œâ”€â”€ gold/
â”‚   â”œâ”€â”€ skala/
â”‚   â””â”€â”€ validasi/
â”œâ”€â”€ sprint/
â”‚   â”œâ”€â”€ sprint-0/
â”‚   â”œâ”€â”€ sprint-1/
â”‚   â”œâ”€â”€ sprint-2/
â”‚   â””â”€â”€ sprint-3/
â”œâ”€â”€ AI_LOG.md
â”œâ”€â”€ log-keputusan.csv
â”œâ”€â”€ pipeline.py
â”œâ”€â”€ unduh_data.py
â””â”€â”€ requirements.txt
```

## 7. Validasi dan Reproduksibilitas

Validasi skema dilakukan menggunakan:

```bash
python -m src.common.skema data/silver/silver.parquet
```

Hasil pemeriksaan yang telah dijalankan:

```text
LOLOS 4,216 baris, 6 seri, 39 wilayah, 6 berkas sumber
```

Pipeline dapat dijalankan menggunakan:

```bash
python pipeline.py
```

### Reproduksi dari awal

Clone repository:

```bash
git clone <URL_REPOSITORY_GITHUB>
cd <NAMA_FOLDER_REPOSITORY>
```

Buat virtual environment dan instal dependensi:

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Linux:**

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Unduh data kasus 07 dan jalankan pipeline:

```bash
python unduh_data.py --kasus 7
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
```

## 8. Dokumentasi dan Keputusan Wrangling

Keputusan pengolahan data dicatat dalam `log-keputusan.csv`, termasuk alasan pemilihan metode, alternatif yang ditolak, dan dampaknya terhadap data.

Dokumentasi pendukung tersedia pada:

- `docs/data-dictionary.md`
- `docs/gold-dictionary.md`
- `reports/validasi.md`
- `reports/anomali.csv`
- `reports/grid-sel-kosong.csv`
- `reports/tim.md`
- `AI_LOG.md`
- Folder `sprint/`

## 9. Anggota Kelompok

| No. | NIM |
|---:|---|
| 1 | 124450043 |
| 2 | 124450068 |
| 3 | 124450078 |
| 4 | 124450095 |
| 5 | 124450098 |

## 10. Keterbatasan

1. Perbedaan definisi indikator membatasi keterbandingan data antarperiode.
2. Pemekaran wilayah menyebabkan perubahan cakupan administratif.
3. Sel kosong pada panel tidak selalu menunjukkan data yang hilang akibat kesalahan.
4. Data WDI dan BPS memiliki perbedaan cakupan serta metodologi sehingga tidak dapat dibandingkan secara langsung tanpa interpretasi.
5. Calon anomali merupakan hasil penyaringan statistik dan struktural, bukan bukti otomatis bahwa suatu nilai salah.

## 11. Lisensi dan Atribusi

Penggunaan data mengikuti ketentuan lisensi dan atribusi masing-masing sumber, yaitu Badan Pusat Statistik dan World Bank. Pengguna disarankan memeriksa ketentuan sumber asli sebelum menggunakan atau mendistribusikan kembali data.

---

**Kelompok 07 â€“ Capstone Data Wrangling**
Program Studi Sains Data
Institut Teknologi Sumatera (ITERA)
