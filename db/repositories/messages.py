from datetime import datetime
from bson import ObjectId
from db.client import get_db
from models.message import MessageDB

COLLECTION = "messages"

async def get_messages_for_conversation(conversation_id: str) -> list[dict]:
    db = get_db()
    cursor = db[COLLECTION].find({"conversationId": conversation_id})
    return await cursor.to_list(length=None)

async def get_message_by_id(message_id: str) -> dict | None:
    db = get_db()
    return await db[COLLECTION].find_one({"messageId": message_id})

async def insert_message(msg: MessageDB) -> str:
    db = get_db()
    doc = msg.model_dump(exclude={"id"}, by_alias=False)
    result = await db[COLLECTION].insert_one(doc)
    return str(result.inserted_id)

async def update_message_text(message_id: str, text: str, token_count: int | None = None):
    """Called as the LLM streams — updates the final text + token count."""
    db = get_db()
    update = {
        "$set": {
            "text": text,
            "unfinished": False,
            "updatedAt": datetime.utcnow(),
        }
    }
    if token_count is not None:
        update["$set"]["tokenCount"] = token_count
    await db[COLLECTION].update_one({"messageId": message_id}, update)

async def build_message_tree(conversation_id: str) -> list[dict]:
    """
    Walk the message tree from root → leaf, returning an ordered 
    flat list suitable for passing to the LLM as chat history.
    
    LibreChat stores messages as a tree (each msg has parentMessageId).
    We need to reconstruct the path from root to the latest leaf.
    """
    messages = await get_messages_for_conversation(conversation_id)
    if not messages:
        return []

    # Index by messageId for O(1) lookup
    by_id = {m["messageId"]: m for m in messages}

    # Build children map
    children: dict[str, list[str]] = {}
    root_id = None
    for m in messages:
        pid = m["parentMessageId"]
        if pid not in children:
            children[pid] = []
        children[pid].append(m["messageId"])
        if pid == "00000000-0000-0000-0000-000000000000":
            root_id = m["messageId"]

    if root_id is None:
        return messages  # fallback: return all messages as-is

    # DFS to find the longest path (most recent branch)
    # For now: always follow the last child (most recent message)
    ordered = []
    current_id = root_id
    while current_id:
        msg = by_id.get(current_id)
        if not msg:
            break
        ordered.append(msg)
        kids = children.get(current_id, [])
        # take the last child — this follows the most recent conversation branch
        current_id = kids[-1] if kids else None

    return ordered