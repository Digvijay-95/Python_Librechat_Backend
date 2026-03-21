import uuid
import json
from datetime import datetime
from fastapi import APIRouter, Header
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from agent.graph import agent_graph
from db.repositories.messages import insert_message, update_message_text
from db.repositories.conversations import create_conversation, add_message_ref
from models.message import MessageDB
from models.conversation import ConversationDB
from config import settings

router = APIRouter()


def build_langchain_messages(messages: list[dict]) -> list:
    """Convert OpenAI message format → LangChain message objects."""
    result = []
    for m in messages:
        role = m.get("role")
        content = m.get("content", "")
        if role == "user":
            result.append(HumanMessage(content=content))
        elif role == "assistant":
            result.append(AIMessage(content=content))
        elif role == "system":
            result.append(SystemMessage(content=content))
    return result


def openai_chunk(content: str, message_id: str) -> str:
    """Format a token chunk in OpenAI SSE format."""
    payload = {
        "id": message_id,
        "object": "chat.completion.chunk",
        "created": int(datetime.utcnow().timestamp()),
        "choices": [{
            "index": 0,
            "delta": {"content": content},
            "finish_reason": None,
        }]
    }
    return f"data: {json.dumps(payload)}\n\n"


def openai_done_chunk(message_id: str) -> str:
    """Final chunk signaling stream completion."""
    payload = {
        "id": message_id,
        "object": "chat.completion.chunk",
        "created": int(datetime.utcnow().timestamp()),
        "choices": [{
            "index": 0,
            "delta": {},
            "finish_reason": "stop",
        }]
    }
    return f"data: {json.dumps(payload)}\n\ndata: [DONE]\n\n"


async def stream_graph(
    conversation_id: str,
    assistant_message_id: str,
    model: str,
    initial_state: dict,
):
    accumulated = ""
    try:
        async for event in agent_graph.astream_events(initial_state, version="v2"):
            if event["event"] == "on_chat_model_stream":
                delta = event["data"]["chunk"].content
                if not delta:
                    continue
                accumulated += delta
                yield openai_chunk(delta, assistant_message_id)

        await update_message_text(assistant_message_id, accumulated)
        yield openai_done_chunk(assistant_message_id)

    except Exception as e:
        yield openai_chunk(f"Error: {str(e)}", assistant_message_id)
        yield openai_done_chunk(assistant_message_id)


@router.post("/chat/completions")
async def chat_completions(
    payload: dict,
    user_id: str = Header(default="699f1723a2cbc7dcd52fada1"),
):
    model = payload.get("model", settings.DEFAULT_MODEL)
    messages = payload.get("messages", [])
    conversation_id = payload.get("conversationId") or str(uuid.uuid4())

    # Extract last user message
    user_text = ""
    for m in reversed(messages):
        if m.get("role") == "user":
            user_text = m.get("content", "")
            break

    # Save user message to MongoDB
    user_message_id = str(uuid.uuid4())
    user_msg = MessageDB(
        user=user_id,
        messageId=user_message_id,
        conversationId=conversation_id,
        parentMessageId="00000000-0000-0000-0000-000000000000",
        role="user",
        sender="User",
        text=user_text,
        isCreatedByUser=True,
        model=None,
        endpoint="ollama",
    )
    user_mongo_id = await insert_message(user_msg)
    await add_message_ref(conversation_id, user_mongo_id)

    # Save assistant placeholder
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
        endpoint="ollama",
    )
    assistant_mongo_id = await insert_message(assistant_msg)
    await add_message_ref(conversation_id, assistant_mongo_id)

    # Build initial graph state from OpenAI messages
    lc_messages = build_langchain_messages(messages)
    initial_state = {
        "messages": lc_messages,
        "conversation_id": conversation_id,
        "user_id": user_id,
        "model": model,
        "endpoint": "ollama",
        "response_text": "",
        "should_use_tool": False,
        "tool_calls": [],
        "awaiting_human": False,
    }

    return StreamingResponse(
        stream_graph(conversation_id, assistant_message_id, model, initial_state),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )