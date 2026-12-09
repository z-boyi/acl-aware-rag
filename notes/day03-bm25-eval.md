# Day 3: hand-written BM25 and the first eval set

Setup: same fixed-size chunks as Day 2 (480 tokens, 100 overlap, page title prepended). Tokenizer: lowercase, `[a-z0-9]+`, small English stopword list, no stemming. BM25 with k1 = 1.5, b = 0.75 and Lucene's IDF, over a hand-written inverted index.

## BM25 vs rank_bm25

```text
build: mine 0.39s, rank_bm25 0.54s
10/10  top1 same=True  hotel limit for business travel
10/10  top1 same=True  how many days of parental leave
10/10  top1 same=True  who approves a laptop purchase
10/10  top1 same=True  what is the on-call rotation for incidents
10/10  top1 same=True  how do I report a phishing email
10/10  top1 same=True  code review approval rules for merge requests
10/10  top1 same=True  when are performance reviews held
10/10  top1 same=True  what is the policy for paid time off
 9/10  top1 same=True  how long do I keep customer data
10/10  top1 same=True  what does the CEO shadow program do
mean overlap@10 9.9
query: mine 2.1 ms, rank_bm25 9.3 ms
```

Observations:

- Overlap of the top 10: 9.9 on average; the top result is the same for all 10 queries. Only "customer data" differs, by one chunk.
- Why the results differ: rank_bm25 uses Robertson's IDF, ln((N - df + 0.5) / (df + 0.5)), which is negative for terms in more than half the chunks; it replaces those with 0.25 x the mean IDF. Lucene's IDF adds 1 inside the log and is always positive. Terms with negative IDF in my data: (fill in from self-test question 4)
- Speed: queries take 2.1 ms with my index vs 9.3 ms with rank_bm25 (about 4x faster). Building takes under a second for both (0.39 s vs 0.54 s), so the build difference does not matter. The inverted index only touches chunks that contain a query term; rank_bm25 scores every chunk for every term.

## Eval set (first 50 questions)

- Files sampled at random, stratified by department, seed 42: 70 files in `eval/sampled_docs.txt`.
- All questions in English, phrased like a new employee would ask (not copying the document's wording); gold = file paths, plus an exact evidence quote.
- The questions were drafted by Claude from my sampled files and reviewed by me. Two sampled files were skipped (measuring-impact.md has no concrete fact; testing-agreement.md is identical to 5 older versions), so line 51 of the sample list was used.
- 4 questions (q004, q008, q038, q047) have two gold files, because the evidence sentence appears in both.
- `check_questions`: 50 questions, 0 problems.

## Version A (BM25) vs vector search

| Version | Retriever | Recall@5 | MRR@10 | ms/query |
| --- | --- | --- | --- | --- |
| A | BM25 | 0.820 | 0.689 | 2.2 |
| A-vector (reference) | bge-m3 | 0.870 | 0.712 | 56.0 |

## Miss analysis

| Cause | BM25 misses | Vector misses | Example |
| --- | --- | --- | --- |
| Different wording | 4 (q025, q030, q033, q047) | 2 (q025, q033) | q025 asks for the "California withholding exemption form"; the page only says "Form CA-590". |
| Word form or tokenization | 3 (q028, q029, q037) | 0 | q029: "Wi-Fi" tokenizes to `wi`, `fi`; the page says "WiFi" (`wifi`), so they never match. |
| Similar sibling or look-alike pages rank higher | 2 (q012 rank 7, q013 rank 6) | 4 (q017, q021, q023, q041) | q013: several mentorship pages exist; only the word "finance" points to the right one. |
| Question or gold problem | 0 | 0 | No questions changed. |

Observations:

- **The two retrievers miss different questions.** Vector search recovers 7 of BM25's 9 misses (q012, q013, q028, q029, q030, q037, q047): the wording and word-form cases, where meaning matches but words don't. BM25 gets 4 questions that vector search misses (q017, q021, q023, q041), where a page with similar meaning outranks the right one; q021 asks whether we can call the product "the best" and vector search returns `engineering/recognition.md`.
- **Only 2 questions are missed by both** (q025 "Form CA-590", q033 "dismiss"). If the two result lists were combined perfectly, 48 of 50 would be found. That is the case for hybrid retrieval with RRF on Day 5.
- **The gap is small.** 0.870 vs 0.820 is 2 to 3 questions out of 50, which may be chance. Day 15's paired bootstrap test will say whether a difference like this is real.
- **Speed:** BM25 takes 2.2 ms per query, vector search 56 ms (about 25x), almost all of it spent encoding the question with bge-m3. The matrix product itself takes milliseconds.

## Next

- Day 4: split chunks at Markdown headings and keep the heading path (fixes the cut headings seen in Day 2), then rerun this eval as version B.
- Day 5: fuse BM25 and vector results with RRF (version C); add 20 Chinese questions, where BM25 alone returns nothing.
