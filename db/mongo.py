from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise Exception("MONGO_URI is not set in .env file")

try:
    client = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=30000,
        connectTimeoutMS=30000,
        socketTimeoutMS=30000
    )
    
    # Test connection
    client.admin.command("ping")
    print("✅ MongoDB connected successfully")
    
    db = client["news"]
    bookmark_collection = db["news-data"]
    user_collection = db["users"]
    
except Exception as e:
    print(f"❌ Connection failed: {e}")
    raise