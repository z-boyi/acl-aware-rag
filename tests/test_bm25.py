import math

import pytest

from rag.retrieve.bm25 import BM25
from rag.retrieve.tokenize import tokenize


def test_tokenize_lowercases_and_drops_stopwords():
    assert tokenize("What is the Hotel limit, in USD?") == ["hotel", "limit", "usd"]


def test_tokenize_keeps_numbers():
    assert tokenize("$300 per night, 7-day lead") == ["300", "per", "night", "7", "day", "lead"]

DOCS = [
    ["hotel", "limit", "300", "usd"],
    ["laptop", "refresh", "policy"],
    ["hotel", "hotel", "booking", "navan", "policy", "travel"],
]


def test_postings_store_term_frequency():
    bm = BM25(DOCS)
    assert bm.postings["hotel"] == [(0, 1), (2, 2)]
    assert bm.postings["policy"] == [(1, 1), (2, 1)]


def test_idf_rare_term_beats_common_term():
    bm = BM25(DOCS)
    assert bm.idf["laptop"] > bm.idf["hotel"] > 0
    assert bm.idf["laptop"] == pytest.approx(math.log(1 + (3 - 1 + 0.5) / (1 + 0.5)))


def test_score_matches_formula():
    bm = BM25(DOCS, k1=1.5, b=0.75)
    avgdl = (4 + 3 + 6) / 3
    idf = math.log(1 + (3 - 2 + 0.5) / (2 + 0.5))
    expected = idf * 1 * 2.5 / (1 + 1.5 * (1 - 0.75 + 0.75 * 4 / avgdl))
    assert bm.scores(["hotel"])[0] == pytest.approx(expected)


def test_search_ranks_and_skips_unmatched_docs():
    bm = BM25(DOCS)
    hits = bm.search(["hotel", "limit"], k=10)
    assert [i for i, _ in hits] == [0, 2]  # doc 1 has no query term, so it is not returned


def test_unknown_terms_return_nothing():
    assert BM25(DOCS).search(["salary"]) == []