import pytest

from rag.eval.metrics import first_hit_rank, recall_at_k, reciprocal_rank

# Chunks come back as file paths, so the same file can appear several times.
RANKED = ["a.md", "b.md", "a.md", "c.md", "d.md", "e.md"]


def test_first_hit_rank():
    assert first_hit_rank(RANKED, {"c.md"}) == 4
    assert first_hit_rank(RANKED, {"z.md"}) is None


def test_recall_counts_each_gold_file_once():
    assert recall_at_k(RANKED, {"a.md"}, k=5) == 1.0
    assert recall_at_k(RANKED, {"a.md", "e.md"}, k=5) == 0.5  # e.md is 6th
    assert recall_at_k(RANKED, {"a.md", "e.md"}, k=6) == 1.0


def test_reciprocal_rank():
    assert reciprocal_rank(RANKED, {"b.md", "d.md"}) == pytest.approx(1 / 2)
    assert reciprocal_rank(RANKED, {"z.md"}) == 0.0