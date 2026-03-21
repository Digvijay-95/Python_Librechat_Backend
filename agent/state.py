from typing import TypedDict, Annotated, List
from langchain_core.messages import BaseMessage
import operator

class AgentState(TypedDict):
    # operator.add means "append to list" instead of "replace"
    # This is LangGraph's reducer pattern — important concept
    messages: Annotated[List[BaseMessage], operator.add]
    
    conversation_id: str
    user_id: str
    model: str
    endpoint: str
    
    # Will be filled by the LLM node
    response_text: str
    
    # These will matter in Phase 3 (tools) and Phase 4 (HITL)
    should_use_tool: bool
    tool_calls: list
    awaiting_human: bool