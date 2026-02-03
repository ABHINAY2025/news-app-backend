from flask import Blueprint, request, jsonify

from services.ai_compare import (
    find_similar_articles,
    compare_articles
)
from services.rss_service import (
    fetch_news_by_category,
    fetch_news_by_region
)
from services.article_utils import hydrate_articles


compare_bp = Blueprint("compare", __name__)


@compare_bp.route("/ai/compare", methods=["POST"])
def compare_news():
    data = request.json or {}
    article = data.get("article")

    # ---------------- VALIDATION ----------------
    if not article or not article.get("content"):
        return jsonify({
            "error": "Article content required"
        }), 400

    main_text = {
        "title": article.get("title"),
        "summary": article.get("summary"),
        "content": article.get("content")
    }

    link = article.get("link")
    category = article.get("category")
    region = article.get("region")

    # ---------------- FETCH CANDIDATES ----------------
    if category:
        candidates = fetch_news_by_category(category.lower())
    elif region:
        candidates = fetch_news_by_region(region.lower())
    else:
        return jsonify({
            "error": "category or region required for comparison"
        }), 400

    # Remove the same article (exact URL match)
    candidates = [
        a for a in candidates
        if a.get("link") and a.get("link") != link
    ]

    # If nothing to compare against
    if not candidates:
        return jsonify({
            "status": "success",
            "title": article.get("title"),
            "summary": article.get("content"),
            "sources_compared": [article.get("source")],
            "similar_articles_found": 0,
            "compared_articles": []
        })

    # Collect all publishers that were considered
    candidate_sources = {
        a.get("source") for a in candidates if a.get("source")
    }

    # ---------------- HYDRATE ARTICLES ----------------
    candidates = hydrate_articles(candidates)

    if not candidates:
        return jsonify({
            "status": "success",
            "title": article.get("title"),
            "summary": article.get("content"),
            "sources_compared": list(candidate_sources | {article.get("source")}),
            "similar_articles_found": 0,
            "compared_articles": []
        })

    # ---------------- EVENT-LEVEL SIMILARITY ----------------
    similar_articles = find_similar_articles(
        main_text,
        candidates
    )

    # Optional debug logging
    print("Similarity Scores:")
    for art in similar_articles:
        print(art.get("source"), art.get("similarity_score"))

    # ---------------- MERGE & SUMMARIZE ----------------
    result = compare_articles(article, similar_articles)

    # Union of publishers compared + matched
    all_sources = set(result["sources_compared"]) | candidate_sources

    return jsonify({
        "status": "success",
        "title": article.get("title"),
        "summary": result["summary"],
        "sources_compared": list(all_sources),
        "similar_articles_found": result["similar_count"],
        "compared_articles": result.get("similar_articles", [])
    })
