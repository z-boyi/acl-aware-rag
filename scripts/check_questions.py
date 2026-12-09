# scripts/check_questions.py
"""Check that every gold file exists and every evidence quote is really in it."""
import re
from pathlib import Path

from rag.eval.dataset import load_questions
from rag.ingest.clean import clean_body, split_front_matter

ROOT = Path("data/raw/handbook/content/handbook")


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def main() -> None:
    questions = load_questions("eval/questions.jsonl")
    problems = 0
    for q in questions:
        texts = []
        for gold in q["gold"]:
            path = ROOT / gold
            if not path.exists():
                print(f"{q['id']}: gold file not found: {gold}")
                problems += 1
                continue
            texts.append(norm(clean_body(split_front_matter(path.read_text(encoding="utf-8"))[1])))
        if texts and not any(norm(q["evidence"]) in t for t in texts):
            print(f"{q['id']}: evidence not found in gold files: {q['evidence'][:60]}")
            problems += 1
    print(f"{len(questions)} questions, {problems} problems")


if __name__ == "__main__":
    main()