from rag.generate.prompt import build_messages


def test_sources_are_numbered_in_order():
    passages = [
        {"title": "Expenses", "path": "finance/expenses.md", "text": "Hotel limit is X."},
        {"title": "Travel", "path": "finance/travel.md", "text": "Book via Navan."},
    ]
    messages = build_messages("What is the hotel limit?", passages)
    assert [m["role"] for m in messages] == ["system", "user"]
    user = messages[1]["content"]
    assert user.index("[1] Expenses") < user.index("[2] Travel")
    assert "What is the hotel limit?" in user