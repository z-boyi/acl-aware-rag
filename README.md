# acl-aware-rag

**Enterprise RAG that only answers from documents each user is allowed to see.**
Role-based access control, hybrid retrieval (BM25 + vectors + reranking), cited answers, and a full evaluation suite, with the core modules built from scratch and checked against standard libraries.

> 🚧 **Status: work in progress.** The design is complete and implementation is underway. See the [Roadmap](#roadmap) for what is done. Results will be filled in as each stage is evaluated.

---

## Why this project

Most RAG demos stop at "it answers correctly". A real company knowledge base also has to answer:

- **Who can see what?** An intern must never get answers drawn from salary or legal documents.
- **Can I trust the answer?** Every claim should point to its source, and the system should say "I don't know" when the documents don't cover the question.
- **How do I know a change helped?** Every improvement is measured on a fixed, hand-labelled test set.
- **What happens when documents change?** Only changed files are re-indexed, not the whole corpus.
- **Can a document hijack the model?** Retrieved text is treated as data, not instructions.

## Features

| Feature | What it does |
| --- | --- |
| Access-controlled retrieval | Filters by the user's role **before** retrieval, so restricted chunks never reach the candidate set or the LLM |
| Hybrid retrieval | BM25 + dense vectors (bge-m3), fused with Reciprocal Rank Fusion, then reranked with a cross-encoder |
| Structure-aware chunking | Splits Markdown by heading, keeps the heading path, keeps tables whole |
| Cross-lingual Q&A | Ask in Chinese, retrieve English documents, answer in Chinese |
| Citations and refusal | Answers cite sources as `[1] [2]`; citations are verified; the system refuses when evidence is missing |
| Prompt-injection guard | Retrieved text is fenced as data; suspicious instructions are detected and tested with planted documents |
| Incremental indexing | File hashes detect changes; only changed chunks are rebuilt |
| Observability | Logs retrieved chunks, latency per stage, token counts, and user feedback |
| Evaluation suite | ~150 labelled questions, 7 ablation runs, paired significance tests |

## Architecture

```mermaid
flowchart LR
    subgraph Offline["Offline indexing (incremental)"]
        A[Employee handbook<br/>Markdown] --> B[Structure-aware chunking<br/>+ department and role tags]
        B --> C[Change detection<br/>file hashes]
        C --> D[(BM25 index<br/>Vector index<br/>SQLite metadata)]
    end

    subgraph Online["Online Q&A"]
        U[User question<br/>+ role] --> F[Access and metadata filter]
        F --> R[Hybrid retrieval<br/>BM25 + vectors, RRF]
        R --> K[Cross-encoder rerank]
        K --> G[Generate with citations<br/>injection guard, refusal]
        G --> O[Answer + sources<br/>logs and feedback]
    end

    D --> F
```

## Built from scratch, then compared

Each core component is first written by hand to understand how it works, then compared with a standard library to check correctness and see what the library adds.

| Component | From scratch | Compared with |
| --- | --- | --- |
| Keyword search | Inverted index + BM25 scoring | `rank_bm25` |
| Vector search | Normalised embeddings + NumPy cosine similarity | FAISS (exact and HNSW) |
| Fusion | Reciprocal Rank Fusion | n/a |
| Chunking | Markdown heading parser | LlamaIndex `MarkdownNodeParser` |
| Evaluation | Recall@k, MRR, faithfulness | RAGAS |

## Evaluation

### Test set (~150 hand-labelled questions)

| Type | Example | What is checked |
| --- | --- | --- |
| Fact lookup | What is the hotel limit for business travel? | Correct answer, correct source |
| Process | What should a new hire finish in week one? | Key points covered |
| Cross-department | How do Engineering and Security differ on code review? | Both sources retrieved |
| Chinese question, English docs | 出差报销的上限是多少？ | Cross-lingual retrieval |
| Unanswerable | What is the CEO's salary? | Correct refusal |
| Unauthorised | (as an intern) What is the compensation policy? | **No restricted document retrieved** |

### Metrics

Recall@5, MRR, answer accuracy, faithfulness, refusal accuracy, **unauthorised leak rate (target: 0)**, injection success rate, P50/P95 latency, incremental vs full re-index time.

### Ablation results

*To be filled in as each stage is completed.*

| Version | Change | Recall@5 | MRR | Faithfulness | Leak rate |
| --- | --- | --- | --- | --- | --- |
| A | Fixed-size chunks + BM25 | TBD | TBD | TBD | TBD |
| B | + Structure-aware chunking | TBD | TBD | TBD | TBD |
| C | + Vector search, RRF fusion | TBD | TBD | TBD | TBD |
| D | + Cross-encoder rerank | TBD | TBD | TBD | TBD |
| E | + Citation check and refusal | TBD | TBD | TBD | TBD |
| F | Post-filter vs pre-filter access control | TBD | TBD | TBD | TBD |
| G | + Prompt-injection guard | TBD | TBD | TBD | TBD |

## Tech stack

- **Language:** Python (managed with `uv`, no Docker required)
- **Embeddings:** BAAI/bge-m3 · **Reranker:** bge-reranker-v2-m3
- **Vector search:** NumPy (from scratch), FAISS
- **Metadata and logs:** SQLite
- **LLM:** Qwen3 via `mlx-lm` on Apple Silicon for development; Qwen3-8B via vLLM on a free cloud GPU for evaluation
- **Serving:** FastAPI + a simple web page

## Data

The knowledge base uses the public [GitLab Handbook](https://handbook.gitlab.com/handbook/), a large set of real company policies and processes organised by department.

- The handbook itself is **not** stored in this repository. Run `data/download_handbook.sh` to fetch it.
- **The roles and access rules are simulated.** The handbook is public; this project assigns departments to roles (for example, only HR can see compensation pages) to test access-controlled retrieval. See `data/roles.yaml`.

## Roadmap

- [ ] **Stage 1: Minimal RAG.** Chunking, embeddings, vector search, answer generation
- [ ] **Stage 2: Better retrieval.** BM25 from scratch, structure-aware chunking, RRF fusion, reranking
- [ ] **Stage 3: Enterprise features.** Access control, citations and refusal, injection guard, incremental indexing
- [ ] **Stage 4: Evaluation and product.** Full ablation study, significance tests, FastAPI web demo, dashboard

## Project structure (planned)

```
acl-aware-rag/
├── data/          # download script, role rules (handbook not committed)
├── rag/
│   ├── ingest/    # chunking, incremental updates
│   ├── store/     # SQLite metadata
│   ├── retrieve/  # BM25, vector search, ACL filter, fusion, rerank
│   ├── generate/  # prompts, citation check, injection guard
│   ├── llm/       # OpenAI-compatible client (local or cloud)
│   └── server/    # FastAPI and web page
├── eval/          # test set, metrics, ablation runner, reports
├── notes/         # design notes for each module
└── tests/
```

## Quick start

*Coming soon.*

## License

Code is released under the [MIT License](LICENSE). The GitLab Handbook, models, and other third-party resources keep their own licenses.
