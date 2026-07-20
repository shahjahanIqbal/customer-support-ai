"""
MongoDB connection + Conversation Memory (Module 8) persistence.
Falls back gracefully to an in-memory store if MongoDB is unreachable, so the
demo still runs without a live database during local development/grading.
"""
from datetime import datetime
from typing import List, Optional
from backend.config import settings

_in_memory_store = {"users": [], "conversations": []}
_use_mongo = True

try:
    from pymongo import MongoClient
    _client = MongoClient(settings.MONGO_URI, serverSelectionTimeoutMS=1500)
    _client.server_info()  # force connection check
    _db = _client[settings.MONGO_DB_NAME]
    _users_col = _db["users"]
    _conversations_col = _db["conversations"]
except Exception:
    _use_mongo = False


def create_user(user_doc: dict) -> str:
    if _use_mongo:
        result = _users_col.insert_one(user_doc)
        return str(result.inserted_id)
    user_doc["_id"] = str(len(_in_memory_store["users"]) + 1)
    _in_memory_store["users"].append(user_doc)
    return user_doc["_id"]


def find_user_by_email(email: str) -> Optional[dict]:
    if _use_mongo:
        return _users_col.find_one({"email": email})
    return next((u for u in _in_memory_store["users"] if u["email"] == email), None)


def save_turn(session_id: str, user_message: str, ai_response: str):
    doc = {
        "session_id": session_id,
        "user_message": user_message,
        "ai_response": ai_response,
        "timestamp": datetime.utcnow(),
    }
    if _use_mongo:
        _conversations_col.insert_one(doc)
    else:
        _in_memory_store["conversations"].append(doc)


def get_history(session_id: str) -> List[dict]:
    if _use_mongo:
        cursor = _conversations_col.find({"session_id": session_id}).sort("timestamp", 1)
        return list(cursor)
    return [c for c in _in_memory_store["conversations"] if c["session_id"] == session_id]


def get_all_conversations() -> List[dict]:
    if _use_mongo:
        return list(_conversations_col.find())
    return _in_memory_store["conversations"]
