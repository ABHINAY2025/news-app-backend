from flask import Blueprint, request, jsonify
from db.mongo import user_collection
import bcrypt
from datetime import datetime

auth_bp = Blueprint("auth", __name__)

# ---------------- REGISTER ----------------
@auth_bp.route("/auth/register", methods=["POST"])
def register():
    data = request.json or {}

    email = data.get("email")
    password = data.get("password")
    name = data.get("name")

    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400

    if user_collection.find_one({"email": email}):
        return jsonify({"error": "User already exists"}), 409

    hashed_password = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    user_collection.insert_one({
        "name": name,
        "email": email,
        "password": hashed_password,
        "created_at": datetime.utcnow()
    })

    return jsonify({
        "status": "success",
        "message": "User registered successfully"
    }), 201


# ---------------- LOGIN ----------------
@auth_bp.route("/auth/login", methods=["POST"])
def login():
    data = request.json or {}
    email = data.get("email")
    password = data.get("password")

    user = user_collection.find_one({"email": email})

    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    if not bcrypt.checkpw(
        password.encode(),
        user["password"]
    ):
        return jsonify({"error": "Invalid credentials"}), 401

    return jsonify({
        "status": "success",
        "user": {
            "_id": str(user["_id"]),   # ✅ VERY IMPORTANT
            "name": user["name"],
            "email": user["email"]
        }
    })
