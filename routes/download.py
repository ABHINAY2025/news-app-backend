from flask import Blueprint, request, send_file, jsonify
from newspaper import Article
from io import BytesIO

download_bp = Blueprint("download", __name__)

@download_bp.route("/download", methods=["POST"])
def download_article():
    data = request.json or {}
    link = data.get("link")

    if not link:
        return jsonify({"error": "link is required"}), 400

    try:
        article = Article(link)
        article.download()
        article.parse()

        content = """
        <html>
          <head>
            <meta charset="utf-8">
            <title>{article.title}</title>
          </head>
          <body>
            <h1>{article.title}</h1>
            <p>{article.text.replace("\n", "<br/>")}</p>
          </body>
        </html>
        """

        buffer = BytesIO(content.encode("utf-8"))

        return send_file(
            buffer,
            as_attachment=True,
            download_name="article.html",
            mimetype="text/html"
        )

    except Exception as e:
        print("Download error:", e)
        return jsonify({"error": "Failed to download article"}), 500