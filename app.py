import feedparser
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from services.rss_service import fetch_news_by_region
from services.rss_service import fetch_news_by_category
from routes.bookmark import bookmark_bp
from routes.download import download_bp
from routes.auth import auth_bp
from routes.compare import compare_bp
from config.rss_sources import RSS_CATEGORIES

import time
import requests
from io import BytesIO

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})


app.register_blueprint(bookmark_bp)
app.register_blueprint(download_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(compare_bp)

SIMILARITY_THRESHOLD = 0.15

def resolve_category_feeds(category: str) -> dict:
    """
    Returns a flat {publisher: feed_url} map
    Works for BOTH flat and nested RSS structures
    """
    category_data = RSS_CATEGORIES.get(category)

    if not category_data:
        return {}

    resolved = {}

    for key, value in category_data.items():
        # FLAT structure: "The Hindu": "url"
        if isinstance(value, str):
            resolved[key] = value

        # NESTED structure: "fitness": { "The Hindu": "url" }
        elif isinstance(value, dict):
            for publisher, url in value.items():
                resolved[publisher] = url

    return resolved

def get_other_publishers(category, current_source):
    feeds = resolve_category_feeds(category)

    return {
        publisher: url
        for publisher, url in feeds.items()
        if publisher != current_source
    }

def fetch_titles(feed_url):
    feed = feedparser.parse(feed_url)
    articles = []

    for entry in feed.entries[:20]:
        articles.append({
            "title": entry.title,
            "link": entry.link
        })

    return articles

def find_similar_articles(input_title, articles):
    corpus = [input_title] + [a["title"] for a in articles]

    print("\n===== SIMILARITY DEBUG =====")
    print("INPUT TITLE:")
    print(input_title)
    print("\nCOMPARING WITH:")

    for i, a in enumerate(articles):
        print(f"{i+1}. {a['title']}")

    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform(corpus)

    similarities = cosine_similarity(vectors[0:1], vectors[1:])[0]

    print("\nSIMILARITY SCORES:")
    for i, score in enumerate(similarities):
        print(f"{round(score, 3)} → {articles[i]['title']}")

    results = []
    for i, score in enumerate(similarities):
        if score >= SIMILARITY_THRESHOLD:
            results.append({
                **articles[i],
                "similarity": round(float(score), 2)
            })

    print("===== END DEBUG =====\n")
    return results



@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "News Backend Running!"})


@app.route("/test", methods=["GET"])
def test_route():
    return jsonify({"message": "Test route working!"})


@app.route("/rss-news", methods=["POST"])
def rss_news():
    data = request.json or {}

    region = data.get("region")

    if not region:
        return jsonify({"error": "Region is required"}), 400

    region = region.lower().strip()

    articles = fetch_news_by_region(region)

    if not articles:
        return jsonify({"error": "Invalid or unsupported region"}), 400

    article_list = [
        {
            "id": a["id"],
            "title": a["title"],
            "image": a["image"],
            "published": a["published"],
            "category": a["category"],
            "source": a["source"],
            "link": a["link"]
        }
        for a in articles
    ]

    return jsonify({
        "status": "success",
        "region": region,
        "articles": article_list
    })

@app.route("/rss-news/category", methods=["POST"])
def rss_news_by_category():
    data = request.json or {}
    category = data.get("category")

    if not category:
        return jsonify({"error": "Category is required"}), 400

    category = category.lower().strip()
    articles = fetch_news_by_category(category)

    if not articles:
        return jsonify({"error": "Invalid or unsupported category"}), 400

    article_list = [
        {
            "id": a["id"],
            "title": a["title"],
            "image": a["image"],
            "published": a["published"],
            "category": a["category"],
            "source": a["source"],
            "link": a["link"]
        }
        for a in articles
    ]

    return jsonify({
        "status": "success",
        "category": category,
        "articles": article_list
    })


@app.route("/article-detail", methods=["POST"])
def article_detail():
    data = request.json
    link = data.get("link") if data else None
    source = data.get("source") if data else None   # ✅ ADD SOURCE

    if not link:
        return jsonify({"error": "link is required"}), 400

    try:
        from newspaper import Article

        article = Article(link)
        article.download()
        article.parse()

        return jsonify({
            "status": "success",
            "article": {
                "title": article.title,
                "content": article.text,
                "image": article.top_image,
                "published": article.publish_date.isoformat() if article.publish_date else "",
                "link": link,
                "source": source   # ✅ RETURN SOURCE
            }
        })

    except Exception as e:
        print("[ARTICLE DETAIL ERROR]", e)
        return jsonify({"error": "Failed to fetch article"}), 500

@app.route("/proxy-image")
def proxy_image():
    image_url = request.args.get("url")
    if not image_url:
        return "Missing URL", 400

    try:
        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        r = requests.get(image_url, headers=headers, timeout=10)

        # 🔐 IMPORTANT: validate response
        if r.status_code != 200:
            return "Image fetch failed", 400

        content_type = r.headers.get("Content-Type", "image/jpeg")

        return send_file(
            BytesIO(r.content),
            mimetype=content_type,
            max_age=60 * 60   # cache for 1 hour
        )

    except Exception as e:
        print("Proxy image error:", e)
        return "Error loading image", 500

@app.route("/compare-article", methods=["POST"])
def compare_article():
    data = request.json

    title = data["title"]
    category = data["category"]
    current_source = data["source"]

    publishers = get_other_publishers(category, current_source)

    compared_results = {}

    for source, feed_url in publishers.items():
        rss_articles = fetch_titles(feed_url)
        similar = find_similar_articles(title, rss_articles)

        if similar:
            compared_results[source] = similar

    return jsonify({
        "status": "success",
        "sources_compared": list(publishers.keys()),
        "matches": compared_results
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
