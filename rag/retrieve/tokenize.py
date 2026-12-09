import re

_WORD = re.compile(r"[a-z0-9]+")

# Very common English words match almost every chunk,
# so they add noise to BM25 scores without helping ranking.
STOPWORDS = frozenset(
    """a an and are as at be been but by can do does for from has have how i if in
    into is it its may of on or our should so than that the their there these they
    this to was we were what when where which who why will with you your""".split()
)


def tokenize(text: str) -> list[str]:
    """Lowercase, keep runs of letters and digits, drop stopwords."""
    return [w for w in _WORD.findall(text.lower()) if w not in STOPWORDS]