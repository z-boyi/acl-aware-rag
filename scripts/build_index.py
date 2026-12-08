import json
import time
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

from rag.ingest.chunk import split_ids
from rag.ingest.clean import clean_body, split_front_matter

ROOT = Path("data/raw/handbook/content/handbook")
OUT = Path("data/index")
CHUNK_SIZE, OVERLAP, MIN_WORDS = 480, 100, 20


def main() -> None:
    start = time.time()
    model = SentenceTransformer("BAAI/bge-m3", device="mps").half()
    model.max_seq_length = 512
    tok = model.tokenizer

    chunks, n_files = [], 0
    for path in sorted(ROOT.rglob("*.md")):
        meta, body = split_front_matter(path.read_text(encoding="utf-8"))
        body = clean_body(body)
        if len(body.split()) < MIN_WORDS:
            continue
        n_files += 1
        rel = path.relative_to(ROOT)
        title = str(meta.get("title") or rel.stem)
        ids = tok.encode(body, add_special_tokens=False)
        for i, piece in enumerate(split_ids(ids, CHUNK_SIZE, OVERLAP)):
            chunks.append({
                "id": f"{rel}#{i}",
                "path": str(rel),
                "dept": rel.parts[0],
                "title": title,
                "text": f"{title}\n\n{tok.decode(piece)}",
            })
    print(f"{n_files} files -> {len(chunks)} chunks")

    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "chunks.jsonl", "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    emb = model.encode(
        [c["text"] for c in chunks],
        batch_size=16,
        normalize_embeddings=True,
        show_progress_bar=True,
    )
    np.save(OUT / "embeddings.npy", emb.astype(np.float32))
    print(f"embeddings {emb.shape}, {time.time() - start:.0f}s")


if __name__ == "__main__":
    main()
    