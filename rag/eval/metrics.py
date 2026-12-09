def first_hit_rank(ranked_paths: list[str], gold: set[str]) -> int | None:
    """1-based rank of the first result whose file is a gold file, or None."""
    for rank, path in enumerate(ranked_paths, start=1):
        if path in gold:
            return rank
    return None


def recall_at_k(ranked_paths: list[str], gold: set[str], k: int) -> float:
    """Share of the gold files that appear in the top k results."""
    return len(gold & set(ranked_paths[:k])) / len(gold)


def reciprocal_rank(ranked_paths: list[str], gold: set[str]) -> float:
    rank = first_hit_rank(ranked_paths, gold)
    return 0.0 if rank is None else 1.0 / rank