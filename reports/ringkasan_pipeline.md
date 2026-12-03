# Ringkasan run pipeline.py

Ditulis otomatis oleh `python pipeline.py`. Jangan disunting manual.

- Berkas mentah cocok dengan MANIFEST.csv: **14**
- Berkas mentah terbaca di tahap ekstraksi: **14**
- Validasi: **19/19 aturan lolos** (rincian di `reports/validasi.md`)

## Keluaran

| Berkas | Baris | Kolom | sha256 (12 awal) |
|---|---:|---:|---|
| `data/silver/silver.parquet` | 1,439 | 11 | `25b3b5eae447` |
| `data/gold/panel_provinsi.parquet` | 628 | 16 | `cd64e700dd76` |
| `data/gold/tabel_nasional.parquet` | 114 | 16 | `ebfd0c4594cf` |
| `data/gold/tabel_nasional_lebar.parquet` | 30 | 8 | `85ec0759eca5` |
| `data/gold/rekonsiliasi.parquet` | 36 | 11 | `a3b4d628adbf` |

## Aturan satu nilai per sel (#20), juga tertulis di log-keputusan.csv

| Keputusan | Aturan | Baris disisihkan |
|---|---|---:|
| K-014 | Snapshot terbaru per sel | 0 |
| K-016 | Periode tahunan murni | 0 |
| K-015 | Rincian sebanding (subkelompok WHO tetap di Silver) | 697 |
| K-017 | Penanda outlier dan patahan (tanpa membuang baris) | 0 |

Silver 1,439 baris → terpilih ke Gold 742; 697 baris subkelompok tetap hanya di Silver.

## Rekonsiliasi (#24)

| Seri utama | Pembanding | Berpasangan | Tanpa pasangan | Rata-rata selisih |
|---|---|---:|---:|---:|
| var1473 | SN.ITK.DEFC.ZS | 8 | 17 | +2.06 poin persen |
| var1474 | SN.ITK.MSFI.ZS | 8 | 3 | +0.05 poin persen |

## SQL (#23): data/capstone.sqlite

| Tabel | Baris Parquet | Baris SQL | Cocok |
|---|---:|---:|:---:|
| silver | 1,439 | 1,439 | ya |
| panel_provinsi | 628 | 628 | ya |
| tabel_nasional | 114 | 114 | ya |
| tabel_nasional_lebar | 30 | 30 | ya |
| rekonsiliasi | 36 | 36 | ya |
