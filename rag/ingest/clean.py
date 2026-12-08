import re

import yaml

_FRONT_MATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)
_PAIRED = ("alert", "details", "panel", "card", "cardpane", "note")
_PAIRED_TAG = re.compile(
    r"\{\{[<%]\s*/?\s*(?:" + "|".join(_PAIRED) + r")\b.*?[>%]\}\}", re.DOTALL
)
_ANY_SHORTCODE = re.compile(r"\{\{[<%].*?[>%]\}\}", re.DOTALL)
_ATTR_LINE = re.compile(r"^\{\.[\w-]+\}\s*$", re.MULTILINE)
_HTML_TAG = re.compile(r"<[^>\n]+>")
_BLANK_LINES = re.compile(r"\n{3,}")


def split_front_matter(text: str) -> tuple[dict, str]:
    m = _FRONT_MATTER.match(text)
    if not m:
        return {}, text
    meta = yaml.safe_load(m.group(1)) or {}
    return meta, text[m.end():]


def clean_body(body: str) -> str:
    body = _PAIRED_TAG.sub("", body)      # keep the text inside paired shortcodes
    body = _ANY_SHORTCODE.sub("", body)   # drop the rest (youtube, include, ...)
    body = _ATTR_LINE.sub("", body)
    body = _HTML_TAG.sub("", body)
    body = _BLANK_LINES.sub("\n\n", body)
    return body.strip()