import uuid
import json
from datetime import datetime
from fastapi import APIRouter, Header
from fastapi.responses import StreamingResponse
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage
from db.repositories.messages import insert_message, update_message_text, build_message_tree
from db.repositories.conversations import create_conversation, add_message_ref
from models.message import MessageDB
from models.conversation import ConversationDB
from config import settings
from agent.graph import agent_graph

router = APIRouter()


def get_llm(model: str) -> ChatOllama:
    return ChatOllama(model=model, base_url=settings.OLLAMA_BASE_URL)


def build_langchain_messages(tree: list[dict]) -> list:
    """Convert MongoDB message tree → LangChain message objects."""
    messages = []
    for m in tree:
        text = m.get("text", "")
        if not text:
            continue
        if m.get("isCreatedByUser"):
            messages.append(HumanMessage(content=text))
        else:
            messages.append(AIMessage(content=text))
    return messages


async def stream_graph(
        conversation_id:str,
        assistant_message_id:str,
        initial_state:dict,
):
    """
    astream_events is LangGraph's streaming API.
    It emits events for everything happening in the graph:
    - on_chat_model_stream  → individual tokens from LLM
    - on_chain_start/end    → node entering/exiting  
    - on_tool_start/end     → tool calls (Phase 3)
    
    version="v2" is the latest event schema — always use this.
    """
    accumulated = ""

    try:
        async for event in agent_graph.astream_events(initial_state, version="v2"):
            print(f"EVENT: {event['event']} | NODE: {event.get('name','')}")
            kind = event["event"]

            # We only care about token chunks right now
            if kind == "on_chat_model_stream":
                delta = event["data"]["chunk"].content
                if not delta:
                    continue
                accumulated += delta
                payload = json.dumps({
                    "text": accumulated,
                    "messageId": assistant_message_id,
                    "conversationId": conversation_id,
                    "created": int(datetime.utcnow().timestamp()),
                })
                yield f"data: {payload}\n\n"

        # Persist to MongoDB after stream completes
        await update_message_text(assistant_message_id, accumulated)
        yield "data: [DONE]\n\n"

    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"
        yield "data: [DONE]\n\n"
        

async def stream_response(
    conversation_id: str,
    assistant_message_id: str,
    model: str,
    lc_messages: list,
):
    llm = get_llm(model)
    accumulated = ""

    try:
        async for chunk in llm.astream(lc_messages):
            delta = chunk.content
            if not delta:
                continue
            accumulated += delta
            payload = json.dumps({
                "text": accumulated,
                "messageId": assistant_message_id,
                "conversationId": conversation_id,
                "created": int(datetime.utcnow().timestamp()),
            })
            yield f"data: {payload}\n\n"

        # Persist final response to MongoDB
        await update_message_text(assistant_message_id, accumulated)
        yield "data: [DONE]\n\n"

    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"
        yield "data: [DONE]\n\n"


@router.post("/ask")
async def ask(
    payload: dict,
    user_id: str = Header(default="699f1723a2cbc7dcd52fada1"),
):
    text = payload.get("text", "")
    model = payload.get("model", settings.DEFAULT_MODEL)
    endpoint = payload.get("endpoint", "ollama")
    conversation_id = payload.get("conversationId")
    parent_message_id = payload.get("parentMessageId", "00000000-0000-0000-0000-000000000000")

    # 1. Create conversation if new
    if not conversation_id:
        conversation_id = str(uuid.uuid4())
        conv = ConversationDB(
            user=user_id,
            conversationId=conversation_id,
            model=model,
            endpoint=endpoint,
            endpointType="custom",
            agent_id=f"ollama__{model}",
            title=text[:50],
        )
        await create_conversation(conv)

    # 2. Save user message
    user_message_id = str(uuid.uuid4())
    user_msg = MessageDB(
        user=user_id,
        messageId=user_message_id,
        conversationId=conversation_id,
        parentMessageId=parent_message_id,
        role="user",
        sender="User",
        text=text,
        isCreatedByUser=True,
        model=None,
        endpoint=endpoint,
    )
    user_mongo_id = await insert_message(user_msg)
    await add_message_ref(conversation_id, user_mongo_id)

    # 3. Reconstruct context from message tree
    tree = await build_message_tree(conversation_id)
    lc_messages = build_langchain_messages(tree)

    # 4. Save assistant message placeholder
    assistant_message_id = str(uuid.uuid4())
    assistant_msg = MessageDB(
        user=user_id,
        messageId=assistant_message_id,
        conversationId=conversation_id,
        parentMessageId=user_message_id,
        role="assistant",
        sender=model,
        text="",
        unfinished=True,
        isCreatedByUser=False,
        model=model,
        endpoint=endpoint,
    )
    assistant_mongo_id = await insert_message(assistant_msg)
    await add_message_ref(conversation_id, assistant_mongo_id)

    initial_state ={
        "messages": lc_messages,
        "conversation_id": conversation_id,
        "user_id": user_id,
        "model":model,
        "endpoint":endpoint,
        "response_text":"",
        "should_use_tool": False,
        "tool_calls":[],
        "awaiting_human":False
    }


    # 5. Stream back
    return StreamingResponse(
        stream_graph(conversation_id, assistant_message_id, initial_state),
        media_type="text/event-stream",
        headers={"Cache-Control":"no-cache", "X-Accel-Buffering":"no"},
    )
    # return StreamingResponse(
    #     stream_response(conversation_id, assistant_message_id, model, lc_messages),
    #     media_type="text/event-stream",
    #     headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    # )