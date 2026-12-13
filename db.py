import os
from datetime import datetime, timezone
from dotenv import load_dotenv
import certifi
from pymongo import MongoClient
from bson import ObjectId

load_dotenv()
client = MongoClient(os.getenv("MONGODB_URI"), tlsCAFile=certifi.where())
db = client["mortgage_assistant"]
chats = db["chats"]


def save_chat(question, answer, sources, topic=None):
    """Save one question + answer. Returns its ID."""
    doc = {
        "question": question,
        "answer": answer,
        "pages": [s["page"] for s in sources],
        "topic": topic,
        "feedback": None,
        "created_at": datetime.now(timezone.utc),
    }
    result = chats.insert_one(doc)
    return str(result.inserted_id)


def set_feedback(chat_id, value):
    """Store 'up' or 'down' for a chat. Returns True if found."""
    result = chats.update_one({"_id": ObjectId(chat_id)},
                              {"$set": {"feedback": value}})
    return result.matched_count == 1


def recent_chats(limit=10):
    """Return the newest chats first."""
    docs = chats.find().sort("created_at", -1).limit(limit)
    return [{
        "id": str(d["_id"]),
        "question": d["question"],
        "answer": d["answer"],
        "topic": d.get("topic"),
        "feedback": d.get("feedback"),
        "created_at": d["created_at"].isoformat(),
    } for d in docs]


if __name__ == "__main__":
    print(client.admin.command("ping"))
