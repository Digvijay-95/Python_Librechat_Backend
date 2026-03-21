# inspect_schema.py
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import json
from datetime import datetime

MONGO_URI = "mongodb://127.0.0.1:27017/LibreChat"  # change if yours differs
DB_NAME   = "LibreChat"

def serialize(doc: dict) -> dict:
    """Make MongoDB doc JSON-printable."""
    out = {}
    for k, v in doc.items():
        if isinstance(v, datetime):
            out[k] = f"<datetime> {v.isoformat()}"
        elif hasattr(v, '__str__') and type(v).__name__ == 'ObjectId':
            out[k] = f"<ObjectId> {str(v)}"
        elif isinstance(v, dict):
            out[k] = serialize(v)
        elif isinstance(v, list):
            out[k] = [serialize(i) if isinstance(i, dict) else str(i) for i in v]
        else:
            out[k] = v
    return out

async def inspect_collection(db, name: str):
    col = db[name]
    count = await col.count_documents({})
    print(f"\n{'='*60}")
    print(f"Collection: {name}  ({count} documents)")
    print('='*60)

    if count == 0:
        print("  (empty — send a message in LibreChat first)")
        return

    # Print one real sample document
    doc = await col.find_one({})
    print("\n--- Sample document ---")
    print(json.dumps(serialize(doc), indent=2))

    # Print all unique keys seen across first 20 docs
    all_keys = set()
    async for d in col.find().limit(20):
        all_keys.update(d.keys())

    print(f"\n--- All field names seen (across first 20 docs) ---")
    for k in sorted(all_keys):
        print(f"  {k}")

async def main():
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DB_NAME]

    collections = await db.list_collection_names()
    print(f"Collections found: {collections}")

    # The two we care most about
    priority = ["conversations", "messages"]
    others   = [c for c in collections if c not in priority]

    for name in priority + others:
        await inspect_collection(db, name)

    client.close()

if __name__ == "__main__":
    asyncio.run(main())