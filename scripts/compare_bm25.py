import json
import time

from rank_bm25 import BM25Okapi

from rag.retrieve.bm25 import BM25
from rag.retrieve.tokenize import tokenize

QUERIES = [
    "hotel limit for business travel",
    "how many days of parental leave",
    "who approves a laptop purchase",
    "what is the on-call rotation for incidents",
    "how do I report a phishing email",
    "code review approval rules for merge requests",
    "when are performance reviews held",
    "what is the policy for paid time off",
    "how long do I keep customer data",
    "what does the CEO shadow program do",
]


def main() -> None:
    with open("data/index/chunks.jsonl", encoding="utf-8") as f:
        chunks = [json.loads(line) for line in f]
    docs = [tokenize(c["text"]) for c in chunks]

    t0 = time.perf_counter()
    mine = BM25(docs)
    t1 = time.perf_counter()
    lib = BM25Okapi(docs)
    t2 = time.perf_counter()
    print(f"build: mine {t1 - t0:.2f}s, rank_bm25 {t2 - t1:.2f}s")

    overlaps, t_mine, t_lib = [], 0.0, 0.0
    for q in QUERIES:
        qt = tokenize(q)
        s = time.perf_counter()
        a = [i for i, _ in mine.search(qt, k=10)]
        t_mine += time.perf_counter() - s
        s = time.perf_counter()
        b = lib.get_top_n(qt, list(range(len(chunks))), n=10)
        t_lib += time.perf_counter() - s
        overlaps.append(len(set(a) & set(b)))
        print(f"{len(set(a) & set(b)):2d}/10  top1 same={a[0] == b[0]}  {q}")
    n = len(QUERIES)
    print(f"mean overlap@10 {sum(overlaps) / n:.1f}")
    print(f"query: mine {t_mine / n * 1000:.1f} ms, rank_bm25 {t_lib / n * 1000:.1f} ms")


if __name__ == "__main__":
    main()