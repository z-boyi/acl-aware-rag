import math

import pytest

from rag.retrieve.bm25 import BM25
from rag.retrieve.tokenize import tokenize


def test_tokenize_lowercases_and_drops_stopwords():
    assert tokenize("What is the Hotel limit, in USD?") == ["hotel", "limit", "usd"]


def test_tokenize_keeps_numbers():
    assert tokenize("$300 per night, 7-day lead") == ["300", "per", "night", "7", "day", "lead"]