import heapq
import math
from collections import Counter, defaultdict


class BM25:
    """Okapi BM25 over an inverted index: term -> [(doc_id, term_frequency), ...]."""

    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.n_docs = len(docs)
        self.doc_len = [len(d) for d in docs]
        self.avgdl = sum(self.doc_len) / self.n_docs
        self.postings: dict[str, list[tuple[int, int]]] = defaultdict(list)
        for doc_id, tokens in enumerate(docs):
            for term, tf in Counter(tokens).items():
                self.postings[term].append((doc_id, tf))
        # Lucene's IDF: always positive, even for terms in more than half the docs.
        self.idf = {
            term: math.log(1 + (self.n_docs - len(p) + 0.5) / (len(p) + 0.5))
            for term, p in self.postings.items()
        }

    def scores(self, query: list[str]) -> dict[int, float]:
        """Score only the docs that contain at least one query term."""
        scores: dict[int, float] = defaultdict(float)
        for term in query:
            idf = self.idf.get(term)
            if idf is None:
                continue
            for doc_id, tf in self.postings[term]:
                norm = self.k1 * (1 - self.b + self.b * self.doc_len[doc_id] / self.avgdl)
                scores[doc_id] += idf * tf * (self.k1 + 1) / (tf + norm)
        return scores

    def search(self, query: list[str], k: int = 10) -> list[tuple[int, float]]:
        # Ties are broken by doc_id so results are reproducible.
        return heapq.nlargest(k, self.scores(query).items(), key=lambda x: (x[1], -x[0]))