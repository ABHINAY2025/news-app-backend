import feedparser
from newspaper import Article
from services.classifier import classify_article
from config.rss_sources import RSS_SOURCES, RSS_STATES, RSS_CATEGORIES

# 🔒 Limits
PER_FEED_LIMIT = 10   # Each RSS link gives 10 articles


def fetch_rss_news(feed_url, source_name, limit=PER_FEED_LIMIT):
    feed = feedparser.parse(feed_url)
    articles = []

    for idx, entry in enumerate(feed.entries[:limit]):
        article_data = {
            "id": f"{source_name}-{idx}",   # stable ID
            "title": entry.title,
            "summary": entry.summary if hasattr(entry, "summary") else "",
            "published": entry.get("published", ""),
            "link": entry.link,
            "image": "",
            "content": "",
            "category": "General",
            "source": source_name
        }

        try:
            article = Article(entry.link)
            article.download()
            article.parse()

            article_data["content"] = article.text
            article_data["image"] = article.top_image

            combined_text = article_data["title"] + " " + article_data["content"]
            article_data["category"] = classify_article(combined_text)

        except Exception as e:
            print(f"[ERROR] {source_name}:", e)

        articles.append(article_data)

    return articles


def fetch_news_by_region(region):
    """
    region: india | world | telangana | andhra_pradesh | etc
    """
    articles = []

    if region in RSS_SOURCES:
        sources = RSS_SOURCES[region]
        # handle sub-category (national/international)
        for _, source_map in sources.items():
            for source_name, rss_url in source_map.items():
                articles.extend(fetch_rss_news(rss_url, source_name))

    elif region in RSS_STATES:
        sources = RSS_STATES[region]
        for source_name, rss_url in sources.items():
            articles.extend(fetch_rss_news(rss_url, source_name))

    return articles


def fetch_news_by_category(category):
    """
    category: sports | business | science | entertainment | etc
    """
    articles = []

    if category not in RSS_CATEGORIES:
        return []

    category_sources = RSS_CATEGORIES[category]

    # handle nested categories (political_pulse, cartoons, etc.)
    for key, value in category_sources.items():
        if isinstance(value, dict):
            for source_name, rss_url in value.items():
                articles.extend(fetch_rss_news(rss_url, source_name))
        else:
            # flat structure
            articles.extend(fetch_rss_news(category_sources[key], key))

    return articles
