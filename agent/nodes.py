from langchain_ollama import ChatOllama
from langchain_core.messages import AIMessage
from agent.state import AgentState
from config import settings


def get_llm(model: str) -> ChatOllama:
    # streaming=True is required for astream_events to emit tokens
    return ChatOllama(model=model, base_url=settings.OLLAMA_BASE_URL, streaming=True)


async def llm_node(state: AgentState) -> dict:
    """
    Calls the LLM with the current message history.
    Returns a dict — LangGraph merges this into the state.
    Only return keys you want to UPDATE.
    """
    llm = get_llm(state["model"])
    
    # state["messages"] contains the full history as LangChain message objects
    response: AIMessage = await llm.ainvoke(state["messages"])
    
    return {
        # operator.add reducer will APPEND this to existing messages
        "messages": [response],
        "response_text": response.content,
        "should_use_tool": False,   # Phase 3: tool detection goes here
    }