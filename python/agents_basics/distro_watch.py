import html
import re
import sys
import xml.etree.ElementTree as ET

import ollama
import requests

MODEL = "qwen3.5:4b"
TIMEOUT = 10

FEED_URL = "https://distrowatch.com/news/dww.xml"
HEADERS = {"User-Agent": "Mozilla/5.0"}
MAX_CHARS = 4000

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

def local(tag):
    return tag.rsplit("}", 1)[-1]


def get_items(limit):
    r = requests.get(FEED_URL, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    root = ET.fromstring(r.content)

    items = []
    for el in root.iter():
        if local(el.tag) != "item":
            continue
        fields = {local(child.tag): (child.text or "").strip() for child in el}
        items.append(fields)
    return items[:limit]


def clean(description):
    text = re.sub(r"<br\s*/?>", "\n", description, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", html.unescape(text))
    text = html.unescape(text)
    text = re.sub(r"^.*?This week in DistroWatch Weekly:", "", text, flags=re.S)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n", text)
    return text.strip()[:MAX_CHARS]


def summarize_es(title, text):
    response = ollama.chat(
        model=MODEL,
        think=False,
        options={"temperature": 0},
        messages=[
            {
                "role": "system",
                "content": (
                    "Resume en español, en 3 a 5 frases simples, las noticias del texto. "
                    "No traduzcas nombres de distribuciones ni de programas. "
                    "Responde únicamente con el resumen."
                ),
            },
            {"role": "user", "content": f"{title}\n\n{text}"},
        ],
    )
    return response["message"]["content"].strip()


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    print(f"agent to translate {MODEL}")

    for i, item in enumerate(get_items(limit), start=1):
        try:
            title = item.get("title", "")
            text = clean(item.get("description", ""))

            print(f"{i}. {to_spanish(title)}")
            print(f"   Original: {title}")
            print(f"   Fecha: {item.get('date', '')[:10]}")
            print(f"   Resumen: {summarize_es(title, text)}")
            print(f"   Enlace: {item.get('link', '')}\n")
        except (requests.RequestException, ollama.ResponseError) as e:
            print(f"{i}. Error: {e}\n")


if __name__ == "__main__":
    main()
