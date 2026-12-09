"""Pick files for eval questions at random, in proportion to each department's size."""
import json
import random
from collections import Counter, defaultdict

N_SAMPLES, MIN_CHUNKS, SEED = 70, 2, 42


def main() -> None:
    chunks_per_file: Counter[str] = Counter()
    with open("data/index/chunks.jsonl", encoding="utf-8") as f:
        for line in f:
            chunks_per_file[json.loads(line)["path"]] += 1

    by_dept = defaultdict(list)
    for path, n in sorted(chunks_per_file.items()):
        if n >= MIN_CHUNKS:  # very short pages rarely hold a fact worth asking about
            by_dept[path.split("/")[0]].append(path)

    total = sum(len(v) for v in by_dept.values())
    rng = random.Random(SEED)
    picked = []
    for dept, paths in sorted(by_dept.items()):
        quota = max(1, round(N_SAMPLES * len(paths) / total))
        picked += rng.sample(paths, min(quota, len(paths)))
        print(f"{dept:16s} {len(paths):4d} files -> {quota} picked")

    rng.shuffle(picked)
    with open("eval/sampled_docs.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(picked) + "\n")
    print(f"{len(picked)} files written to eval/sampled_docs.txt")


if __name__ == "__main__":
    main()