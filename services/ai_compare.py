from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from transformers import pipeline
import nltk
import re
# Download tokenizer once
nltk.download("punkt")

# -----------------------------
# LOAD MODELS (LOAD ONCE)
# -----------------------------
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

summarizer = pipeline(
    "text2text-generation",
    model="facebook/bart-large-cnn",
    device=-1   # CPU (safe for Windows)
)

# -----------------------------
# HELPER: CLEAN & LIMIT TEXT
# -----------------------------
def build_compare_text(article, max_chars=1200):
    """
    Create a compact representation of an article
    for semantic comparison.
    """
    text = (
        (article.get("title") or "") + " " +
        (article.get("summary") or "") + " " +
        (article.get("content") or "")
    )

    # Normalize whitespace & limit size
    text = " ".join(text.split())
    return text[:max_chars]


# -----------------------------
# SIMILARITY
# -----------------------------
def find_similar_articles(main_text, articles, threshold=0.28):

    main_event_core = extract_event_core({
        "content": main_text
    })

    candidate_cores = []
    candidate_articles = []

    for a in articles:
        if not a.get("title"):
            continue

        core = extract_event_core(a)

        # reject empty / weak articles
        if len(core.split()) < 20:
            continue

        candidate_cores.append(core)
        candidate_articles.append(a)

    if not candidate_articles:
        return []

    texts = [main_event_core] + candidate_cores

    embeddings = embedding_model.encode(
        texts,
        normalize_embeddings=True
    )

    similarities = cosine_similarity(
        embeddings[0:1],
        embeddings[1:]
    )[0]

    similar_articles = []
    for idx, score in enumerate(similarities):
        if score >= threshold:
            art = candidate_articles[idx].copy()
            art["similarity_score"] = round(float(score), 3)
            art["match_type"] = "same_event"
            similar_articles.append(art)

    return sorted(
        similar_articles,
        key=lambda x: x["similarity_score"],
        reverse=True
    )



# -----------------------------
# SUMMARIZATION
# -----------------------------
def summarize_text(text):
    words = text.split()

    if len(words) < 120:
        return text

    text = text[:3000]

    result = summarizer(
        text,
        max_length=160,
        min_length=70,
        do_sample=False
    )[0]

    # ✅ safe extraction (works across versions)
    return result.get("summary_text") or result.get("generated_text") or text
# -----------------------------
# COMPARISON
# -----------------------------
def compare_articles(main_article, similar_articles):
    """
    Merge content + summarize.
    """

    combined_text = main_article.get("content", "")
    sources = {main_article.get("source")}
    print("Main article source:", main_article.get("source"))

    for art in similar_articles:
        combined_text += "\n" + art.get("content", "")
        sources.add(art.get("source"))

    summary = summarize_text(combined_text)

    return {
        "sources_compared": list(sources),
        "summary": summary,
        "similar_count": len(similar_articles),
        "similar_articles": [
            {
                "title": a.get("title"),
                "source": a.get("source"),
                "link": a.get("link"),
                "similarity_score": a.get("similarity_score")
            }
            for a in similar_articles
        ]
    }
# =============================
# EVENT NORMALIZATION (ADD HERE)
# =============================
def normalize_event_text(article):
    """
    Converts an article into an EVENT-focused text
    """

    text_parts = []

    if article.get("title"):
        text_parts.append(article["title"])

    if article.get("summary"):
        text_parts.append(article["summary"])

    if article.get("content"):
        text_parts.append(article["content"][:600])

    text = " ".join(text_parts)

    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()

def extract_event_core(article):
    """
    Extracts the event-focused core of an article.
    """
    text = ""

    if article.get("title"):
        text += article["title"] + ". "

    if article.get("summary"):
        text += article["summary"]
    elif article.get("content"):
        text += article["content"][:500]

    # normalize
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()[:600]
