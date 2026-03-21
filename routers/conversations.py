# from fastapi import APIRouter, Header, HTTPException
# from db.utils import serialize_doc

# from db.repositories.conversations import (
#     get_conversations_for_user,
#     get_conversation,
#     create_conversation,
#     update_conversation,
# )
# from models.conversation import ConversationDB, ConversationUpdate

# router = APIRouter()

# # LibreChat sends the userId in the header — we'll extract it here.
# # Later we'll replace this with real JWT auth.
# def get_user_id(x_user_id: str = Header(default="699f1723a2cbc7dcd52fada1")) -> str:
#     return x_user_id


# @router.get("/convs")
# async def list_conversations(user_id: str = Header(default="699f1723a2cbc7dcd52fada1")):
#     # convs = await get_conversations_for_user(user_id)
#     # # Serialize ObjectId to string for JSON response
#     # for c in convs:
#     #     c["_id"] = str(c["_id"])
#     # return {"conversations": convs}
#     convs = await get_conversations_for_user(user_id)
#     return {"conversations": [serialize_doc(c) for c in convs]}


# @router.get("/convs/{conversation_id}")
# async def get_conv(
#     conversation_id: str,
#     user_id: str = Header(default="699f1723a2cbc7dcd52fada1")
# ):
#     # conv = await get_conversation(conversation_id, user_id)
#     # if not conv:
#     #     raise HTTPException(status_code=404, detail="Conversation not found")
#     # conv["_id"] = str(conv["_id"])
#     # return conv
#     conv = await get_conversation(conversation_id, user_id)
#     if not conv:
#         raise HTTPException(status_code=404, detail="Conversation not found")
#     return serialize_doc(conv)


# @router.post("/convs")
# async def create_conv(
#     payload: dict,
#     user_id: str = Header(default="699f1723a2cbc7dcd52fada1")
# ):
#     conv = ConversationDB(
#         user=user_id,
#         model=payload.get("model", "gemma3:4b"),
#         endpoint=payload.get("endpoint", "ollama"),
#         endpointType="custom",
#         agent_id=f"ollama__{payload.get('model', 'gemma3:4b')}",
#         title=payload.get("title", "New Chat"),
#     )
#     inserted_id = await create_conversation(conv)
#     return {"conversationId": conv.conversationId, "_id": inserted_id}


# @router.patch("/convs/{conversation_id}")
# async def patch_conv(
#     conversation_id: str,
#     payload: ConversationUpdate,
#     user_id: str = Header(default="699f1723a2cbc7dcd52fada1")
# ):
#     await update_conversation(conversation_id, user_id, payload)
#     return {"success": True}


from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import JSONResponse
from db.repositories.conversations import get_conversations_for_user, get_conversation, create_conversation, update_conversation
from models.conversation import ConversationDB, ConversationUpdate
from db.utils import serialize_doc

router = APIRouter()

@router.get("/convs")
async def list_conversations(user_id: str = Header(default="699f1723a2cbc7dcd52fada1")):
    convs = await get_conversations_for_user(user_id)
    print(type(convs))
    return JSONResponse({"conversations": [serialize_doc(c) for c in convs]})

@router.get("/convs/{conversation_id}")
async def get_conv(conversation_id: str, user_id: str = Header(default="699f1723a2cbc7dcd52fada1")):
    conv = await get_conversation(conversation_id, user_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return JSONResponse(serialize_doc(conv))

@router.post("/convs")
async def create_conv(payload: dict, user_id: str = Header(default="699f1723a2cbc7dcd52fada1")):
    conv = ConversationDB(user=user_id, model=payload.get("model", "gemma3:4b"), endpoint=payload.get("endpoint", "ollama"), endpointType="custom", agent_id=f"ollama__{payload.get('model', 'gemma3:4b')}", title=payload.get("title", "New Chat"))
    inserted_id = await create_conversation(conv)
    return JSONResponse({"conversationId": conv.conversationId, "_id": inserted_id})

@router.patch("/convs/{conversation_id}")
async def patch_conv(conversation_id: str, payload: ConversationUpdate, user_id: str = Header(default="699f1723a2cbc7dcd52fada1")):
    await update_conversation(conversation_id, user_id, payload)
    return JSONResponse({"success": True})