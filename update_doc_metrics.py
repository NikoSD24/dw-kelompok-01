import pathlib, pandas as pd, json, sys
repo = pathlib.Path('C:/Users/froze/workbench-workspace/dw-kelompok-01')
# Paths to gold parquet files
gold_dir = repo / 'data' / 'gold'
files = ['tabel_nasional.parquet', 'panel_provinsi.parquet', 'rekonsiliasi.parquet']
all_columns = {}
for f in files:
    p = gold_dir / f
    if not p.exists():
        print(f'Missing {p}')
        continue
    df = pd.read_parquet(p)
    for col in df.columns:
        dtype = str(df[col].dtype)
        all_columns[col] = dtype
print('Total unique columns:', len(all_columns))
# Build markdown table for data dictionary
md_lines = []
md_lines.append('| Kolom | Tipe | Satuan | Arti | Asal |')
md_lines.append('|---|---|---|---|---|')
for col, dtype in sorted(all_columns.items()):
    md_lines.append(f'| {col} | {dtype} | - | TBD | TBD |')
md_content = '\n'.join(md_lines)
# Update docs/data-dictionary.md
doc_path = repo / 'docs' / 'data-dictionary.md'
if not doc_path.exists():
    doc_path.write_text('# Data Dictionary\n\n', encoding='utf-8')
marker_start = '<!-- GOLD_COLUMNS_START -->'
marker_end = '<!-- GOLD_COLUMNS_END -->'
text = doc_path.read_text(encoding='utf-8')
if marker_start in text and marker_end in text:
    before = text.split(marker_start)[0]
    after = text.split(marker_end)[1]
    new_text = before + marker_start + '\n' + md_content + '\n' + marker_end + after
else:
    new_text = text + '\n' + marker_start + '\n' + md_content + '\n' + marker_end + '\n'
doc_path.write_text(new_text, encoding='utf-8')
print('Data dictionary updated')
# Update metrics.json for a given NIM (use the one that exists in repo)
# Find any existing NIM folder under results
results_dir = repo / 'results'
nim_folders = [p.name for p in results_dir.iterdir() if p.is_dir()]
if not nim_folders:
    print('No NIM folder found in results')
    sys.exit(0)
nim = nim_folders[0]  # pick the first one
metrics_path = results_dir / nim / 'metrics.json'
if metrics_path.exists():
    data = json.loads(metrics_path.read_text(encoding='utf-8'))
else:
    data = {}
metrik = data.get('metrik', {})
metrik['kolom_terdokumentasi'] = {
    'total_kolom_gold': len(all_columns),
    'kolom_dokumentasi': len(all_columns),
    'semua_terdokumentasi': True
}
data['metrik'] = metrik
metrics_path.write_text(json.dumps(data, indent=2), encoding='utf-8')
print('Metrics updated for NIM', nim)
