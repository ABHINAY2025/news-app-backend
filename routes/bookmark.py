from flask import Blueprint, request, jsonify
from db.mongo import bookmark_collection
from datetime import datetime
from bson import ObjectId
from bson.errors import InvalidId

bookmark_bp = Blueprint("bookmark", __name__)

# ---------------- TEST ----------------
@bookmark_bp.route("/bookmark/test", methods=["GET"])
def bookmark_test():
    return jsonify({
        "status": "success",
        "message": "Bookmark API is working!"
    }), 200


# ---------------- ADD BOOKMARK ----------------
@bookmark_bp.route("/bookmark", methods=["POST"])
def add_bookmark():
    data = request.json or {}

    required = ["user_id", "title", "link", "image", "source"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"{field} is required"}), 400

    try:
        user_object_id = ObjectId(data["user_id"])
    except (InvalidId, TypeError):
        return jsonify({"error": "Invalid user_id"}), 400

    # 🔒 prevent duplicates PER USER
    if bookmark_collection.find_one({
        "user_id": user_object_id,
        "link": data["link"]
    }):
        return jsonify({
            "status": "success",
            "message": "Already bookmarked"
        }), 200
    article_date = data.get("article_date") or None


    bookmark_collection.insert_one({
        "user_id": user_object_id,
        "title": data["title"],
        "link": data["link"],
        "image": data["image"],
        "source": data["source"],
        "article_date": article_date,
        "saved_date": datetime.utcnow()
    })

    return jsonify({
        "status": "success",
        "message": "Bookmark saved"
    }), 201


# ---------------- GET USER BOOKMARKS ----------------
@bookmark_bp.route("/bookmark", methods=["GET"])
def get_bookmarks():
    try:
        user_id = request.args.get("user_id")

        if not user_id:
            return jsonify({"error": "user_id required"}), 400

        user_id = str(user_id).strip()
        user_object_id = ObjectId(user_id)

        bookmarks = list(
            bookmark_collection.find(
                {"user_id": user_object_id},
                {"_id": 0, "user_id": 0}  # Exclude both _id and user_id
            ).sort("saved_date", -1)
        )

        # Convert datetime objects to ISO strings
        for bm in bookmarks:
            if "saved_date" in bm and isinstance(bm["saved_date"], datetime):
                bm["saved_date"] = bm["saved_date"].isoformat()
            if "article_date" in bm and isinstance(bm["article_date"], datetime):
                bm["article_date"] = bm["article_date"].isoformat()

        return jsonify({
            "status": "success",
            "data": bookmarks
        }), 200

    except Exception as e:
        print("🔥 GET /bookmark ERROR:", e)
        return jsonify({
            "error": "Internal server error",
            "details": str(e)
        }), 500


# ---------------- DELETE BOOKMARK ----------------
@bookmark_bp.route("/bookmark", methods=["DELETE"])
def delete_bookmark():
    data = request.json or {}

    link = data.get("link")
    user_id = data.get("user_id")

    if not link or not user_id:
        return jsonify({"error": "link and user_id required"}), 400

    try:
        user_object_id = ObjectId(user_id)
    except (InvalidId, TypeError):
        return jsonify({"error": "Invalid user_id"}), 400

    bookmark_collection.delete_one({
        "user_id": user_object_id,
        "link": link
    })

    return jsonify({
        "status": "success",
        "message": "Bookmark removed"
    }), 200


# ---------------- CHECK BOOKMARK (USER SPECIFIC) ----------------
@bookmark_bp.route("/bookmark/check", methods=["POST"])
def check_bookmark():
    data = request.json or {}

    link = data.get("link")
    user_id = data.get("user_id")

    if not link or not user_id:
        return jsonify({"error": "link and user_id required"}), 400

    try:
        user_object_id = ObjectId(user_id)
    except Exception:
        return jsonify({"error": "Invalid user_id"}), 400

    exists = bookmark_collection.find_one({
        "user_id": user_object_id,
        "link": link
    }) is not None

    return jsonify({
        "status": "success",
        "saved": exists
    }), 200

