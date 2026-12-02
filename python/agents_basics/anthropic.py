import html
import re
import sys

import ollama
import requests

MODEL = "qwen3.5:4b"
TIMEOUT = 10

print(f"model to translate{MODEL}")
def to_spanish(text):
    response = ollama.chat(
        model=MODEL,
        think=False,
        messages=[
            {
                "role": "system",
                "content": (
                    "Eres un traductor. Traduce al español el texto del usuario. "
                    "Responde únicamente con la traducción, sin comillas ni explicaciones. No traduzcas nombres propios"
                ),
            },
            {"role": "user", "content": text},
        ],
    )
    return response["message"]["content"].strip()

BASE = "https://www.anthropic.com"
HEADERS = {"User-Agent": "Mozilla/5.0"}
MAX_CHARS = 6000


def get_page(url):
    r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    return r.text


def get_post_urls(limit):
    page = get_page(f"{BASE}/news")
    paths = re.findall(r'href="(/news/[a-z0-9][a-z0-9-]*)"', page)
    return [BASE + p for p in list(dict.fromkeys(paths))[:limit]]


def meta(page, prop):
    m = re.search(rf'<meta[^>]+(?:property|name)="{prop}"[^>]+content="([^"]*)"', page)
    return html.unescape(m.group(1)).strip() if m else ""


def body_text(page):
    m = re.search(r"<article.*?</article>|<main.*?</main>", page, re.S)
    chunk = m.group(0) if m else page
    chunk = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", chunk, flags=re.S)
    chunk = re.sub(r"<[^>]+>", " ", chunk)
    return re.sub(r"\s+", " ", html.unescape(chunk)).strip()[:MAX_CHARS]


def summarize_es(title, text):
    response = ollama.chat(
        model=MODEL,
        think=False,
        messages=[
            {
                "role": "system",
                "content": (
                    "Resume en español, en 3 frases simples, el artículo que te den. "
                    "Responde únicamente con el resumen."
                ),
            },
            {"role": "user", "content": f"Título: {title}\n\n{text}"},
        ],
    )
    return response["message"]["content"].strip()


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 5

    for i, url in enumerate(get_post_urls(limit), start=1):
        try:
            page = get_page(url)
            title = meta(page, "og:title") or url.rsplit("/", 1)[-1]

            print(f"{i}. {to_spanish(title)}")
            print(f"   Inglés: {title}")
            print(f"   Resumen: {summarize_es(title, body_text(page))}")
            print(f"   Enlace: {url}\n")
        except (requests.RequestException, ollama.ResponseError) as e:
            print(f"{i}. Error con {url}: {e}\n")


if __name__ == "__main__":
    main()
