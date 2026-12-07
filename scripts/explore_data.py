import sys
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else "data/raw/handbook/content/handbook")
files = Counter()
words = Counter()
sizes = []
for path in root.rglob("*.md"):
    rel = path.relative_to(root)
    dept = rel.parts[0] if len(rel.parts) > 1 else "(root)"
    n = len(path.read_text(encoding="utf-8").split())
    files[dept] += 1
    words[dept] += n
    sizes.append((n, rel))

print(f"{'department':<18}{'files':>7}{'words':>10}")
for dept, n in files.most_common():
    print(f"{dept:<18}{n:>7}{words[dept]:>10}")
print(f"{'TOTAL':<18}{sum(files.values()):>7}{sum(words.values()):>10}")
sizes.sort()
print("longest:", sizes[-3:])
print("under 20 words:", sum(1 for n, _ in sizes if n < 20))