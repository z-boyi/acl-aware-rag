from rag.llm.client import strip_think


def test_removes_closed_think_block():
    assert strip_think("<think>\n让我想想\n</think>\n\n答案是 42") == "答案是 42"


def test_keeps_text_without_think():
    assert strip_think("  你好  ") == "你好"


def test_removes_empty_think_block():
    assert strip_think("<think>\n\n</think>\n\n好的") == "好的"


def test_unfinished_think_returns_empty():
    # If max_tokens is too small, the model may be cut off mid-thought
    assert strip_think("<think>还没想完……") == ""