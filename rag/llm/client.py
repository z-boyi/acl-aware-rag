import os
import re
import sys

import httpx

BASE_URL = os.getenv("LLM_BASE_URL", "http://127.0.0.1:8080/v1")
MODEL = os.getenv("LLM_MODEL", "Qwen/Qwen3-4B-MLX-4bit")

_CLOSED_THINK = re.compile(r"<think>.*?</think>", re.DOTALL)
_OPEN_THINK = re.compile(r"<think>.*\Z", re.DOTALL)


def strip_think(text: str) -> str:
    text = _CLOSED_THINK.sub("", text)
    text = _OPEN_THINK.sub("", text)
    return text.strip()


def chat(messages: list[dict], temperature: float = 0.0, max_tokens: int = 512) -> str:
    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    resp = httpx.post(f"{BASE_URL}/chat/completions", json=payload, timeout=120.0)
    resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"]
    return strip_think(content)


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "用一句话介绍你自己。"
    print(chat([{"role": "user", "content": question + " /no_think"}]))