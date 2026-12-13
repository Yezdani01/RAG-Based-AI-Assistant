"""One-time conversion of the project's trusted local joblib files to portable JSON."""
from pathlib import Path
import json
import joblib
ROOT = Path(__file__).resolve().parents[1]
rows = []
for source, name in [('video', 'stanford-lecture-embeddings.joblib'), ('pdf', 'Machine-Learning_notes_embeddings.joblib')]:
    frame = joblib.load(ROOT / name).drop(columns=['embedding'])
    for row in json.loads(frame.to_json(orient='records')):
        row['source'] = source
        row['id'] = f'{source}-{len(rows)}'
        rows.append(row)
(ROOT / 'data' / 'corpus.json').write_text(json.dumps(rows, ensure_ascii=False), encoding='utf-8')
print(f'Exported {len(rows)} source passages.')
