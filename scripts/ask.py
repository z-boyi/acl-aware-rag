import json
import sys
import time

import numpy as np
from sentence_transformers import SentenceTransformer

from rag.generate.prompt import build_messages
from rag.llm.client import chat
from rag.retrieve.vector import top_k


def main() -> None:
    question = " ".join(sys.argv[1:])
    with open("data/index/chunks.jsonl", encoding="utf-8") as f:
        chunks = [json.loads(line) for line in f]
    matrix = np.load("data/index/embeddings.npy")
    model = SentenceTransformer("BAAI/bge-m3", device="mps").half()

    t0 = time.time()
    query = model.encode(question, normalize_embeddings=True).astype(np.float32)
    hits = top_k(query, matrix, k=5)
    t1 = time.time()
    answer = chat(build_messages(question, [chunks[i] for i, _ in hits]), max_tokens=400)
    t2 = time.time()

    print(answer)
    print("\nSources:")
    for n, (i, score) in enumerate(hits, start=1):
        print(f"[{n}] {score:.3f}  {chunks[i]['id']}")
    print(f"\nretrieval {t1 - t0:.2f}s, generation {t2 - t1:.1f}s")


if __name__ == "__main__":
    main()