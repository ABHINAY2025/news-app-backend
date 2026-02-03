CATEGORY_KEYWORDS = {
"Politics": [
    "government", "governance", "minister", "prime minister", "cabinet",
    "parliament", "lok sabha", "rajya sabha", "assembly", "legislature",
    "election", "polls", "voting", "campaign", "manifesto",
    "supreme court", "high court", "judiciary", "verdict",
    "policy", "law", "bill", "ordinance", "constitution",
    "bjp", "congress", "aap", "dmk", "aiadmk", "trs",
    "opposition", "ruling party", "coalition",
    "diplomacy", "foreign policy", "treaty",
    "reservation", "amendment", "governor", "president"
],
"Sports": [
    "match", "series", "tournament", "championship",
    "cricket", "football", "hockey", "tennis", "badminton",
    "ipl", "bpl", "isl", "fifa", "icc",
    "olympics", "asian games", "commonwealth",
    "player", "coach", "captain", "team",
    "score", "goal", "run", "wicket", "boundary",
    "stadium", "ground", "arena",
    "injury", "fitness", "training",
    "selection", "ranking", "medal",
    "referee", "umpire", "league"
]
,
"Technology": [
    "technology", "tech", "innovation",
    "artificial intelligence", "ai", "machine learning", "deep learning",
    "software", "hardware", "firmware",
    "startup", "founder", "vc", "funding",
    "internet", "web", "cloud", "saas",
    "app", "application", "platform",
    "digital", "cyber", "cybersecurity", "hacking",
    "blockchain", "crypto", "bitcoin",
    "data", "database", "big data", "analytics",
    "automation", "robotics", "iot",
    "chip", "semiconductor", "processor"
],
"Business": [
    "business", "industry", "corporate", "enterprise",
    "market", "stock", "share", "equity",
    "economy", "economic", "gdp", "inflation",
    "trade", "export", "import",
    "investment", "investor", "portfolio",
    "company", "firm", "startup", "msme",
    "revenue", "profit", "loss", "turnover",
    "bank", "banking", "finance", "loan", "credit",
    "merger", "acquisition", "ipo",
    "tax", "gst", "budget",
    "manufacturing", "supply chain"
],
"Education": [
    "education", "learning", "teaching",
    "school", "college", "university", "campus",
    "student", "teacher", "faculty", "professor",
    "exam", "examination", "test", "assessment",
    "ugc", "aicte", "cbse", "icse", "ncert",
    "curriculum", "syllabus", "course",
    "admission", "enrollment", "semester",
    "degree", "diploma", "certificate",
    "result", "marks", "grade",
    "scholarship", "fellowship",
    "online learning", "e-learning", "mooc",
    "research", "phd", "thesis"
]
}

def classify_article(text: str) -> str:
    if not text:
        return "General"

    text = text.lower()

    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                return category

    return "General"
