import pytest

from rag.ingest.chunk import split_ids
from rag.ingest.clean import clean_body, split_front_matter


def test_front_matter_is_parsed():
    meta, body = split_front_matter("---\ntitle: Expenses\n---\n\nHello")
    assert meta == {"title": "Expenses"}
    assert body.strip() == "Hello"


def test_no_front_matter():
    meta, body = split_front_matter("Hello")
    assert meta == {} and body == "Hello"


def test_paired_shortcode_keeps_inner_text():
    text = '{{% alert title="Note" color="danger" %}}Keep me.{{% /alert %}}'
    assert clean_body(text) == "Keep me."


def test_standalone_shortcode_is_removed():
    assert clean_body('Watch this:\n{{< youtube "abc123" >}}\nDone.') == "Watch this:\n\nDone."


def test_attribute_line_and_html_are_removed():
    out = clean_body('Welcome\n{.h2}\n\n<i class="x"></i> Quick Links')
    assert "{.h2}" not in out and "<i" not in out
    assert "Welcome" in out and "Quick Links" in out


def test_split_ids_overlap():
    chunks = split_ids(list(range(10)), size=4, overlap=1)
    assert chunks == [[0, 1, 2, 3], [3, 4, 5, 6], [6, 7, 8, 9]]


def test_split_ids_short_input():
    assert split_ids([1, 2, 3], size=500, overlap=100) == [[1, 2, 3]]


def test_split_ids_rejects_bad_overlap():
    with pytest.raises(ValueError):
        split_ids([1, 2, 3], size=4, overlap=4)