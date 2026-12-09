"""Score retrieval on eval/questions.jsonl: Recall@5 and MRR@10, per question and overall."""
import argparse
import json
import time
from pathlib import Path

from rag.eval.dataset import load_questions
from rag.eval.metrics import first_hit_rank, recall_at_k, reciprocal_rank
from rag.retrieve.bm25 import BM25
from rag.retrieve.tokenize import tokenize

K = 10


def bm25_searcher(chunks: list[dict]):
    index = BM25([tokenize(c["text"]) for c in chunks])
    return lambda q: [i for i, _ in index.search(tokenize(q), k=K)]


def vector_searcher(chunks: list[dict]):
    import numpy as np
    from sentence_transformers import SentenceTransformer

    from rag.retrieve.vector import top_k

    matrix = np.load("data/index/embeddings.npy")
    model = SentenceTransformer("BAAI/bge-m3", device="mps").half()

    def search(q: str) -> list[int]:
        query = model.encode(q, normalize_embeddings=True).astype(np.float32)
        return [i for i, _ in top_k(query, matrix, k=K)]

    return search


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--retriever", choices=["bm25", "vector"], default="bm25")
    parser.add_argument("--name", default=None, help="report name, e.g. A")
    args = parser.parse_args()
    name = args.name or args.retriever

    with open("data/index/chunks.jsonl", encoding="utf-8") as f:
        chunks = [json.loads(line) for line in f]
    questions = load_questions("eval/questions.jsonl")
    search = (bm25_searcher if args.retriever == "bm25" else vector_searcher)(chunks)
    search("warm up")  # the first call can be slow (GPU start-up); keep it out of the timing

    rows, start = [], time.perf_counter()
    for q in questions:
        paths = [chunks[i]["path"] for i in search(q["question"])]
        gold = set(q["gold"])
        rows.append({
            "id": q["id"],
            "question": q["question"],
            "gold": q["gold"],
            "rank": first_hit_rank(paths, gold),
            "recall@5": recall_at_k(paths, gold, 5),
            "rr": reciprocal_rank(paths, gold),
            "top5": paths[:5],
        })
    elapsed = time.perf_counter() - start

    n = len(rows)
    summary = {
        "name": name,
        "retriever": args.retriever,
        "questions": n,
        "recall@5": sum(r["recall@5"] for r in rows) / n,
        "mrr@10": sum(r["rr"] for r in rows) / n,
        "ms_per_query": elapsed / n * 1000,
    }
    out = Path("eval/reports") / f"{name}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=2))

    for r in rows:
        if r["rank"] is None or r["rank"] > 5:
            print(f"MISS {r['id']} rank={r['rank']}  {r['question']}")
            print(f"     gold {r['gold']}  got {r['top5'][:3]}")
    print(
        f"\n{name}: {n} questions  Recall@5 {summary['recall@5']:.3f}  "
        f"MRR@10 {summary['mrr@10']:.3f}  {summary['ms_per_query']:.1f} ms/query  -> {out}"
    )


if __name__ == "__main__":
    main()