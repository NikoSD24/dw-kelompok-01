# Kerawanan Pangan Provinsi Indonesia: pipeline data wrangling BPS, WDI, dan WHO

Repositori Kelompok 1, **Capstone Data Wrangling: Indikator SDG Indonesia dari Banyak Sumber**
(Program Studi Sains Data ITERA, Data Science Workbench), untuk **Kasus 01: Kerawanan pangan provinsi**
(SDG 2). Seri utamanya dari BPS: `var1473`, prevalensi ketidakcukupan konsumsi pangan (PoU, SDG 2.1.1),
dan `var1474`, prevalensi kerawanan pangan sedang atau berat (FIES, SDG 2.1.2), untuk 38 provinsi pada
2017–2025. Pembandingnya dari World Bank WDI (`SN.ITK.DEFC.ZS`, `SN.ITK.MSFI.ZS`) dan WHO GHO
(stunting, overweight, dan wasting balita).

Pipeline membangun ulang semuanya dari data mentah yang diunduh dari sumbernya pada 17–20 Oktober 2026
(lapis Bronze): tabel **Silver** yang rapi dan dapat dilacak ke berkas mentahnya, tabel **Gold** berupa
panel provinsi × periode × indikator dan tabel nasional, basis data **SQLite**, serta tabel
**rekonsiliasi** angka nasional BPS dengan WDI. Repositori ini dibuat dari template
`sains-data/capstone-dw-2026-starter`.

## Cara menjalankan ulang

Repo ini berisi pipeline Kelompok 1 untuk **Kasus 01: Kerawanan pangan provinsi** (BPS `var1473` PoU dan
`var1474` FIES, dengan pembanding WDI dan WHO GHO). Satu perintah membangun ulang Silver, Gold, basis data
SQLite, dan laporan validasi dari data mentah.

**Prasyarat:** Python 3.13 dan Git. Tidak butuh layanan berbayar. Diuji di Windows 11 (CPU, tanpa GPU).

### 1. Klon dan siapkan lingkungan

Windows PowerShell:

```powershell
git clone https://github.com/elsa03-07/dw-kelompok-01
cd dw-kelompok-01
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

Git Bash (Windows) atau Linux/macOS: ganti baris aktivasi dengan `source .venv/Scripts/activate`
(Git Bash) atau `source .venv/bin/activate` (Linux/macOS).

Pastikan `(.venv)` tampil di awal baris sebelum `pip install`, supaya pustaka tidak terpasang di Python
global. Versi setiap pustaka dikunci di `requirements.txt`. Versi lain dapat menulis Parquet yang berbeda
per *byte* walaupun isinya sama.

### 2. Unduh data mentah dan jalankan pipeline

```bash
python unduh_data.py --kasus 1
python pipeline.py
```

`unduh_data.py` mengisi `data/raw/` (tidak di-commit) dan memeriksa sha256 ke-14 berkas terhadap
`data/raw/MANIFEST.csv`. `pipeline.py` menjalankan lima tahap: ekstraksi → silver → gold → sql → validasi.

### 3. Periksa hasilnya

```bash
git status --short
python -m src.common.skema data/silver/silver.parquet
python -m unittest discover -s tests
```

| Pemeriksaan | Hasil yang diharapkan |
|---|---|
| `unduh_data.py --kasus 1` | 14 berkas cocok dengan `MANIFEST.csv` |
| `pipeline.py` | 19/19 aturan validasi lolos (12 Silver, 6 Gold/rekonsiliasi, 1 SQL); 5 tabel SQL sama jumlah barisnya dengan Parquet |
| `git status --short` | kosong: semua keluaran yang dihasilkan ulang identik dengan yang di-commit |
| Pemeriksa skema | LOLOS: 1.439 baris, 7 seri, 39 wilayah |
| Unit test | 25 tes OK |

Uji klon bersih pada 3 Desember 2026 selesai dalam sekitar 3,5 menit, termasuk `pip install`. Pipeline
sendiri berjalan kurang dari 10 detik. Rincian uji ada di `reports/reproduksi.md`.

### Keluaran

| Berkas | Isi |
|---|---|
| `data/silver/silver.parquet` | 1.439 baris, 11 kolom, 7 seri dari BPS, WDI, dan WHO, dengan `_berkas_raw` dan `_sha256_raw` |
| `data/gold/panel_provinsi.parquet` | 628 baris: provinsi × periode × indikator, dengan penanda `is_outlier` dan `is_patahan` |
| `data/gold/tabel_nasional.parquet` | 114 baris: angka nasional BPS, WDI, dan WHO berdampingan |
| `data/gold/tabel_nasional_lebar.parquet` | 30 baris: tabel nasional dalam bentuk lebar |
| `data/gold/rekonsiliasi.parquet` | 36 baris: BPS nasional vs WDI, dengan selisih dan kategori |
| `data/capstone.sqlite` | Silver dan keempat tabel Gold dengan kunci primer (dibangun ulang setiap run, tidak di-commit) |
| `reports/ringkasan_pipeline.md` | jumlah baris, kolom, dan sidik sha256 setiap keluaran |

Contoh kueri ke basis data:

```bash
python -c "import sqlite3,pandas as pd; c=sqlite3.connect('data/capstone.sqlite'); print(pd.read_sql('SELECT periode, seri_utama, nilai_utama, nilai_pembanding, selisih, kategori FROM rekonsiliasi WHERE selisih IS NOT NULL ORDER BY seri_utama, periode', c))"
```

### Bila gagal

| Pesan | Penyebab dan solusi |
|---|---|
| `FileNotFoundError: ... data\raw\MANIFEST.csv` | Data mentah belum diunduh. Jalankan `python unduh_data.py --kasus 1` |
| `ModuleNotFoundError: No module named 'pandas'` | Lingkungan belum aktif. Aktifkan `.venv`, lalu ulangi `pip install -r requirements.txt` |
| `git status` menampilkan Parquet berubah | Versi pustaka berbeda dari `requirements.txt`. Jalankan ulang `pip install -r requirements.txt` di `.venv` |

## Mulai

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python unduh_data.py --kasus <N>        # N = nomor di kartu Kasus tim
```

`unduh_data.py` mengisi `data/raw/` dan memeriksa sha256 setiap berkas terhadap
`data/raw/MANIFEST.csv`. Baca `data/KASUS.md`: seri utama, pembanding, dan hal yang perlu
diperhatikan untuk kasus Anda. `data/raw/` tidak di-commit; anggota lain cukup mengunduh ulang.

## Struktur

```text
unduh_data.py          milik starter — unduh paket kasus dari Release dan periksa sha256
pipeline.py            satu perintah reproduksi: ekstraksi -> silver -> gold -> validasi
src/common/            milik starter — jangan diubah: manifest (lineage sha256), skema (pemeriksa Silver),
                       hasil (results/<nim>/metrics.json untuk bukti artefak di Workbench)
src/ekstraksi/         tahap 1: pembaca tiap format
src/silver/            tahap 2–4: profil, pembersihan, penyeragaman
src/gold/              tahap 4–6: reshape panel, integrasi pembanding, penyimpanan SQL
src/skala/             tahap 7: arsip WDI 142 rilis (buat sendiri)
src/validasi/          tahap 8: skema pandera/Great Expectations
data/silver/, data/gold/   keluaran (boleh di-commit bila < 20 MB)
log-keputusan.csv      setiap keputusan wrangling: apa, alternatif yang ditolak, alasan, dampak baris
docs/data-dictionary.md    kamus data Silver dan Gold
results/<nim>/metrics.json   angka hasil komponen Anda: python -m src.common.hasil <nim> nama=angka ...
reports/tim.md, reports/individu/<nim>.md, AI_LOG.md
```

## Tahapan

| Tahap | Pertemuan | Keluaran minimal |
|---|---|---|
| 1. Ekstraksi | X | Pembaca CSV, JSON, XLSX, SDMX; opsional tarik ulang lewat API dan bandingkan dengan snapshot |
| 2. Profil dan anomali | II–III | Statistik deskriptif, boxplot, z-score/IQR per seri |
| 3. Pembersihan | IV–VI | Strategi missing, penanganan outlier dan patahan seri, deduplikasi, format periode dan wilayah |
| 4. Transformasi | VII, IX | Normalisasi/standarisasi, encoding rincian, reshape ke panel |
| 5. Penyimpanan | XI | Silver dan Gold di SQL; mentah sebagai dokumen; alasan pilihannya |
| 6. Integrasi | XII | Seri utama + pembanding nasional; selisih dijelaskan, bukan dihapus |
| 7. Skala | XIII | `python unduh_data.py --arsip-wdi`; revisi seri pembanding antar-142 rilis; pandas vs DuckDB/Dask |
| 8. Dokumentasi dan validasi | XIV–XV | Lineage ke berkas mentah, data dictionary, skema validasi otomatis |

## Yang dilakukan untuk semua tim

- **Skema minimal Silver** (`src/common/skema.py`): `sumber, seri_kode, wilayah_kode, nama_wilayah,
  periode, jenis_periode, rincian, nilai, satuan, _berkas_raw, _sha256_raw`. Kunci unik:
  sumber + seri + wilayah + periode + rincian + berkas. Periksa dengan
  `python -m src.common.skema data/silver/silver.parquet`.
- **Wilayah**: `wilayah_kode` 9999 = Indonesia; provinsi = kode dua digit BPS x 100 (1100 = Aceh),
  susunan 38 provinsi tahun 2025. Aturan pemetaan provinsi pemekaran ditulis di `log-keputusan.csv`.
- **Periode**: `2020` (tahun), `2020-S1` (semester), `2020-Q3` (triwulan), `2020-07` (bulan).
- **Lineage**: `_sha256_raw` diambil dari `src.common.manifest.sha256_raw`, tidak ditulis tangan.
- **Satu perintah**: `python pipeline.py` dari `data/raw/` yang baru diunduh harus menghasilkan
  ulang Silver dan Gold yang di-commit.

## Pembagian peran yang disarankan

Satu anggota memiliki satu komponen dan bertanggung jawab atas keputusannya di log; laporan tim
mengintegrasikan semuanya. Sesuaikan dengan parameter capstone di Workbench.

| Komponen | Isi |
|---|---|
| Ekstraksi dan lineage | tahap 1, `_berkas_raw`/`_sha256_raw`, tarik ulang API |
| Pembersihan | tahap 2–3: missing, outlier, patahan seri, duplikat |
| Transformasi dan panel | tahap 4: format, encoding, reshape, normalisasi |
| Integrasi dan penyimpanan | tahap 5–7: SQL, pembanding nasional, arsip WDI |
| Validasi dan dokumentasi | tahap 8: skema validasi, data dictionary, README |

## Lisensi

Kode starter: MIT. Data: lihat `data/LISENSI.md` setelah mengunduh; basis data turunan yang
diterbitkan memakai ODbL 1.0 dengan atribusi BPS, BNPB, World Bank, WHO, dan ILO.
