import json
from pathlib import Path

REQUIRED = ("id", "question", "gold", "answer", "evidence")


def load_questions(path: str | Path) -> list[dict]:
    """Read one JSON object per line and check the fields every question needs."""
    questions, seen = [], set()
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, start=1):
            if not line.strip():
                continue
            q = json.loads(line)
            missing = [k for k in REQUIRED if not q.get(k)]
            if missing:
                raise ValueError(f"line {n}: missing {missing}")
            if q["id"] in seen:
                raise ValueError(f"line {n}: duplicate id {q['id']}")
            if not isinstance(q["gold"], list):
                raise ValueError(f"line {n}: gold must be a list of file paths")
            seen.add(q["id"])
            questions.append(q)
    return questions