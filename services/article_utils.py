from newspaper import Article

def hydrate_articles(articles, limit=8):
    hydrated = []

    for a in articles[:limit]:
        try:
            art = Article(a["link"])
            art.download()
            art.parse()

            # ✅ accept shorter text for comparison
            if art.text and len(art.text) > 120:
                a["content"] = art.text
                hydrated.append(a)

        except Exception as e:
            print(f"[COMPARE HYDRATE ERROR] {a.get('source')}: {e}")

    return hydrated

