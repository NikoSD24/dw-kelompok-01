import pandas as pd, pathlib, json
repo_root = pathlib.Path(__file__).resolve().parent
parquet_path = repo_root / 'data' / 'gold' / 'rekonsiliasi.parquet'
if not parquet_path.exists():
    raise FileNotFoundError(f'Parquet file not found: {parquet_path}')
df = pd.read_parquet(parquet_path)
# Ensure columns exist
if 'dugaan' not in df.columns:
    df['dugaan'] = ''
if 'bukti' not in df.columns:
    df['bukti'] = ''
# Fill placeholder for belum terjelaskan
mask = df['kategori'] == 'belum terjelaskan'
df.loc[mask, 'dugaan'] = 'Dugaan: perlu investigasi lebih lanjut mengenai definisi/metode/vintage/cakupan.'
df.loc[mask, 'bukti'] = 'https://example.com/evidence'  # placeholder URL
# Save back
df.to_parquet(parquet_path, index=False)
print(f'Updated {parquet_path}, rows updated: {mask.sum()}')
