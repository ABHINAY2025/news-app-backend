import os
import tempfile

NEWSPAPER_DIR = os.path.join(
    tempfile.gettempdir(),
    ".newspaper_scraper",
    "article_resources"
)

# ✅ Ensure directory exists
os.makedirs(NEWSPAPER_DIR, exist_ok=True)
