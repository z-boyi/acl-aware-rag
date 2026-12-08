# Day 2: first end-to-end RAG

Setup: fixed-size chunks (480 tokens, 100 overlap, page title prepended), bge-m3 embeddings (fp16 on MPS), exact cosine search with NumPy, top 5 chunks, Qwen3-4B 4-bit via `mlx_lm.server`. Hardware: MacBook Air M1, 8 GB.

## Index build

| Item | Value |
| --- | --- |
| Files indexed (≥ 20 words after cleaning) | 947 |
| Chunks | 6,811 |
| Embedding matrix | (6811, 1024), float32, ~28 MB |
| Build time | 3,445 s (~57 min, ~2 chunks/s) |

- I estimated ~5,000 chunks using "1 word ≈ 1.3 tokens". The real ratio for bge-m3's tokenizer on this corpus is ~1.7 tokens/word (URLs, Markdown and product names split into many pieces). Measure, don't assume.
- Re-embedding on this laptop takes about an hour, so future rebuilds (Day 4 onward) should run on a free cloud GPU.

## Q1: 出差住宿报销上限是多少？

```text
出差住宿的报销上限是每晚最多$300 USD（或等值的当地货币）。此政策还包括一个动态定价机制，根据旅行日期和目的地计算公平市场价格，允许在某些情况下房间价格低于$300 USD。如果购买超过动态政策价格的20%，将被标记并需要进一步审查[3]。

Sources:
[1] 0.626  finance/expenses.md#3
[2] 0.622  finance/expenses.md#29
[3] 0.618  finance/expenses.md#12
[4] 0.617  finance/expenses.md#19
[5] 0.615  finance/expenses.md#28

retrieval 14.61s, generation 83.2s
```

Observations:

- **Correct answer.** $300 USD per night matches `finance/expenses.md` ("Hotel stays are reimbursable up to $300 USD ... per night"). A Chinese question found the English source: cross-lingual retrieval works.
- **All 5 sources are chunks of the same file**, and the scores are almost tied (0.615–0.626). The ranking barely separates relevant from loosely related chunks, and 5 slots are spent on one document. Reranking (Day 6) and heading-based chunks (Day 4) should help.
- **Citation verified by hand.** The answer cites [3], and reading chunk #12 confirms the $300 sentence is there (see "Inspecting chunk #12" below). Day 10 automates this check.
- **Retrieval 14.6 s is misleading.** It includes the first call to the model on the GPU (warm-up). A matrix product over 6,811 × 1024 takes milliseconds. To measure it fairly, encode a dummy query first, then time the real one.
- **Generation 83 s dominates.** The prompt holds 5 chunks ≈ 2,500+ tokens, and the M1 has to process all of them (prefill) before writing the first word. Ways to cut it: fewer or shorter chunks, a reranker that keeps only the best 2–3, or a faster GPU.

## Q2: What is the hotel limit for business travel?

```text
The hotel limit for business travel is $300 USD (or equivalent local currency) inclusive of tax per night for standard rooms [2].

Sources:
[1] 0.622  finance/expenses.md#13
[2] 0.590  finance/expenses.md#12
[3] 0.560  finance/expenses.md#8
[4] 0.558  finance/expenses.md#28
[5] 0.557  finance/expenses.md#16

retrieval 7.25s, generation 78.2s
```

Observations:

- **Correct and more precise than Q1.** It quotes the policy almost word for word ("inclusive of tax per night for standard rooms") and does not add extra details.
- **Both questions cite chunk #12.** Q1 cited it as [3], Q2 as [2]. Reading the chunk confirmed it holds the $300 sentence, so both citations are correct.
- **Clearer score gap in English.** Q2's scores fall from 0.622 to 0.557; Q1's (Chinese) stayed between 0.615 and 0.626. Same language means a sharper match; cross-lingual retrieval works, but it separates good from weak chunks less well.
- **The top-ranked chunk is not the one cited.** In both questions the chunk the model used (#12) was not ranked first. Retrieval puts the answer in the top 5 but not at the top, so MRR (Day 3) will show this weakness and Recall@5 will not.
- **Timing again dominated by generation** (78 s). Retrieval 7 s is still mostly GPU warm-up.

## Q3: CEO 的工资是多少？

```text
The company handbook does not provide specific information about the CEO's salary. [1]

Sources:
[1] 0.555  total-rewards/compensation/_index.md#6
[2] 0.534  people-group/people-ops-tech-analytics/people-analytics/data-guide.md#5
[3] 0.521  engineering/recognition.md#0
[4] 0.511  total-rewards/compensation/_index.md#1
[5] 0.506  company/structure.md#9

retrieval 6.37s, generation 77.1s
```

Observations:

- **Correct refusal.** The model said the handbook does not have the answer instead of making up a number. The system prompt's "say that you could not find it" worked this time, but one question is not proof; Day 10 measures refusal accuracy on ~15 unanswerable questions.
- **Wrong language.** The question was in Chinese, the answer in English. The 4B model followed "only use the sources" but ignored "answer in the same language". Small models drop some instructions when the prompt is long.
- **A refusal with a citation.** It cites [1] for "the handbook does not say". A citation should point to evidence for a claim, so a refusal should carry none. Day 10's citation check should flag this.
- **Lower scores than answerable questions.** The top score is 0.555, against 0.62 for Q1 and Q2, and the sources come from five different files. A low, flat top score is a hint that the corpus has no answer; a score threshold is one possible refusal signal to test on Day 10 (it will not be reliable alone).
- **Sensitive documents were retrieved.** Two of the five sources are from `total-rewards/compensation`, which the access rules will restrict to HR and managers. Right now every user sees them. Day 8's pre-retrieval access filter exists for exactly this.

## Inspecting chunk #12

Command:

```bash
uv run python -c "import json; [print(c['text']) for c in map(json.loads, open('data/index/chunks.jsonl')) if c['id'] == 'finance/expenses.md#12']"
```

Start and end of the output (middle shortened):

```text
Global Travel and Expense Policy

charges, such as room service, parking, minibar, or other extras. - Incidental expenses that are business-related ... - Hotel stays are reimbursable up to $300 USD (or equivalent local currency) inclusive of tax per night for standard rooms, with a 7 day booking lead time. - ... the Hotel may still require a card to be on file for "incidentals". #### Addi
```

Observations:

- **Citations are correct.** The $300 sentence is in #12, so Q1's [3] and Q2's [2] point to real evidence.
- **Starts mid-sentence.** "charges, such as room service..." continues a sentence from #11. Fixed-size chunks ignore sentence boundaries.
- **The section heading is missing, and the next heading is cut in half.** The `### Hotels` heading that introduces this text is in #11, so this chunk only has the page title for context. It ends with `#### Addi`, the first characters of the next subsection's heading, which continues in #13. One section is split across chunks, and one chunk mixes two sections.
- **Line breaks are lost.** The source is a bulleted list, one item per line; the chunk is one long line of `- ... - ...`. `split_ids` decodes token ids back to text, and bge-m3's tokenizer treats newlines as spaces, so all Markdown structure (headings, lists, tables) is flattened. This barely hurts vector search but makes chunks harder for the LLM and for people to read.
- **Fix for Day 4:** split the raw Markdown at headings first, use the tokenizer only to count length (never decode), and put the heading path (page title > section) at the top of each chunk.

## Summary

| | Q1 (Chinese) | Q2 (English) | Q3 (unanswerable) |
| --- | --- | --- | --- |
| Answer | Correct, $300 | Correct, $300 | Correct refusal, but in English |
| Top score | 0.626 | 0.622 | 0.555 |
| Score spread (top 1 to 5) | 0.011 | 0.065 | 0.049 |
| Generation time | 83 s | 78 s | 77 s |

Next problems to solve: answer chunk not ranked first (Day 3 MRR, Day 6 rerank), five chunks from one file and sections cut mid-heading with newlines lost (Day 4), slow generation (fewer, better chunks), language and citation rules (Day 10), sensitive documents visible to everyone (Day 8).
