from datetime import datetime
from bson import ObjectId
from db.client import get_db
from models.conversation import ConversationDB, ConversationUpdate

COLLECTION = "conversations"

async def get_conversations_for_user(user_id: str, limit: int = 25) -> list[dict]:
    db = get_db()
    cursor = db[COLLECTION].find(
        {"user": user_id, "isArchived": False},
        sort=[("updatedAt", -1)],
        limit=limit
    )
    return await cursor.to_list(length=None)

async def get_conversation(conversation_id: str, user_id: str) -> dict | None:
    db = get_db()
    return await db[COLLECTION].find_one({
        "conversationId": conversation_id,
        "user": user_id
    })

async def create_conversation(conv: ConversationDB) -> str:
    db = get_db()
    doc = conv.model_dump(exclude={"id"}, by_alias=False)
    result = await db[COLLECTION].insert_one(doc)
    return str(result.inserted_id)

async def add_message_ref(conversation_id: str, mongo_object_id: str):
    """Append the ObjectId of a new message to conversations.messages[]."""
    db = get_db()
    await db[COLLECTION].update_one(
        {"conversationId": conversation_id},
        {
            "$push": {"messages": mongo_object_id},
            "$set": {"updatedAt": datetime.utcnow()}
        }
    )

async def update_conversation(conversation_id: str, user_id: str, data: ConversationUpdate):
    db = get_db()
    update_fields = {k: v for k, v in data.model_dump().items() if v is not None}
    update_fields["updatedAt"] = datetime.utcnow()
    await db[COLLECTION].update_one(
        {"conversationId": conversation_id, "user": user_id},
        {"$set": update_fields}
    )

async def update_title(conversation_id: str, title: str):
    db = get_db()
    await db[COLLECTION].update_one(
        {"conversationId": conversation_id},
        {"$set": {"title": title, "updatedAt": datetime.utcnow()}}
    )