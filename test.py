# quick check — run this in python console
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def check():
    c = AsyncIOMotorClient("mongodb://127.0.0.1:27017/LibreChat")
    db = c["LibreChat"]
    # find messages that have content as a list
    doc = await db.messages.find_one({"content": {"$type": "array"}})
    print(doc)

asyncio.run(check())