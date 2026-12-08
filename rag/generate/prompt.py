SYSTEM_PROMPT = (
    "You answer questions about the company handbook using only the numbered sources. "
    "Answer in the same language as the question, in at most 5 sentences. "
    "Cite the sources you used like [1] or [2]. "
    "If the sources do not contain the answer, say that you could not find it."
)


def build_messages(question: str, passages: list[dict]) -> list[dict]:
    blocks = [
        f"[{n}] {p['title']} ({p['path']})\n{p['text']}"
        for n, p in enumerate(passages, start=1)
    ]
    user = "Sources:\n\n" + "\n\n".join(blocks) + f"\n\nQuestion: {question} /no_think"
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]