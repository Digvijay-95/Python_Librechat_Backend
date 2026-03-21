# from fastapi import APIRouter, Header, HTTPException
# from db.repositories.messages import get_messages_for_conversation
# from db.utils import serialize_doc

# router = APIRouter()


# @router.get("/messages/{conversation_id}")
# async def get_messages(
#     conversation_id: str,
#     user_id: str = Header(default="699f1723a2cbc7dcd52fada1")
# ):
#     # messages = await get_messages_for_conversation(conversation_id)
#     # for m in messages:
#     #     m["_id"] = str(m["_id"])
#     # return {"messages": messages}
#     messages = await get_messages_for_conversation(conversation_id)
#     return {"messages": [serialize_doc(m) for m in messages]}

from fastapi import APIRouter, Header
from fastapi.responses import JSONResponse
from db.repositories.messages import get_messages_for_conversation
from db.utils import serialize_doc

router = APIRouter()

@router.get("/messages/{conversation_id}")
async def get_messages(conversation_id: str, user_id: str = Header(default="699f1723a2cbc7dcd52fada1")):
    messages = await get_messages_for_conversation(conversation_id)
    return JSONResponse({"messages": [serialize_doc(m) for m in messages]})