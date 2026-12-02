import sys

import ollama
import requests

MODEL = "qwen3.5:4b"
HN_API = "https://hacker-news.firebaseio.com/v0"
HN_ITEM_URL = "https://news.ycombinator.com/item?id={}"
TIMEOUT = 10


print(f"agent to translate {MODEL}")
def get_top_ids(limit):
    r = requests.get(f"{HN_API}/topstories.json", timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()[:limit]


def get_item(item_id):
    r = requests.get(f"{HN_API}/item/{item_id}.json", timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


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


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 10

    for i, item_id in enumerate(get_top_ids(limit), start=1):
        try:
            item = get_item(item_id)
            if not item or "title" not in item:
                continue

            title_es = to_spanish(item["title"])
            link = item.get("url") or HN_ITEM_URL.format(item_id)

            print(f"{i}. {title_es}")
            print(f"   Original: {item['title']}")
            print(f"   Puntos: {item.get('score', 0)} | Comentarios: {item.get('descendants', 0)}")
            print(f"   Enlace: {link}")
            print(f"   Discusión: {HN_ITEM_URL.format(item_id)}\n")
        except (requests.RequestException, ollama.ResponseError) as e:
            print(f"{i}. Error con el item {item_id}: {e}\n")


if __name__ == "__main__":
    main()
