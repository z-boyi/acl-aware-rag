def split_ids(ids: list[int], size: int = 500, overlap: int = 100) -> list[list[int]]:
    if not 0 <= overlap < size:
        raise ValueError("overlap must be >= 0 and smaller than size")
    step = size - overlap
    chunks = []
    for start in range(0, len(ids), step):
        chunks.append(ids[start:start + size])
        if start + size >= len(ids):
            break
    return chunks