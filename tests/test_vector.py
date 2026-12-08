import numpy as np

from rag.retrieve.vector import top_k


def test_top_k_orders_by_cosine():
    m = np.array([[1, 0], [0, 1], [0.6, 0.8]], dtype=np.float32)
    q = np.array([0.8, 0.6], dtype=np.float32)
    assert [i for i, _ in top_k(q, m, k=2)] == [2, 0]  # scores: 0.8, 0.6, 0.96