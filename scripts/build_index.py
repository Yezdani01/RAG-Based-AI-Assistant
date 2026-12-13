from pathlib import Path
import hashlib
import json
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'UI'))
from process_incoming import corpus, embedding_model, EMBED_MODEL
rows = corpus()
print(f'Embedding {len(rows)} passages with {EMBED_MODEL}', flush=True)
matrix = np.asarray(list(embedding_model().passage_embed([r['text'] for r in rows], batch_size=32)), dtype=np.float32)
np.save(ROOT / 'data/embeddings.npy', matrix, allow_pickle=False)
(ROOT / 'data/index.json').write_text(json.dumps({'model': EMBED_MODEL, 'corpus_sha256': hashlib.sha256((ROOT / 'data/corpus.json').read_bytes()).hexdigest(), 'rows': len(rows)}))
print(f'Index ready: {matrix.shape}', flush=True)
