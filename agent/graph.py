# # agent/graph.py
# from langgraph.graph import StateGraph, END
# from langgraph.checkpoint.mongodb import MongoDBSaver
# from typing import TypedDict, List, Annotated
# from langchain_core.messages import BaseMessage
# import operator

# class AgentState(TypedDict):
#     messages: Annotated[List[BaseMessage], operator.add]
#     conversation_id: str
#     should_use_tool: bool
#     pending_tool_calls: list
#     awaiting_human: bool

# def build_graph(llm, tools, checkpointer):
#     graph = StateGraph(AgentState)
    
#     graph.add_node("load_context", load_context_node)
#     graph.add_node("llm_node", llm_node)
#     graph.add_node("tool_node", tool_node)
#     graph.add_node("hitl_node", hitl_node)     # Human-in-the-loop
#     graph.add_node("save_response", save_response_node)
    
#     graph.set_entry_point("load_context")
#     graph.add_edge("load_context", "llm_node")
    
#     # The router — tool vs plain reply vs HITL
#     graph.add_conditional_edges("llm_node", route_after_llm, {
#         "tool": "tool_node",
#         "hitl": "hitl_node",
#         "end": "save_response"
#     })
#     graph.add_edge("tool_node", "llm_node")    # loop back after tool
#     graph.add_edge("hitl_node", "llm_node")    # resume after human approves
#     graph.add_edge("save_response", END)
    
#     return graph.compile(
#         checkpointer=checkpointer,
#         interrupt_before=["hitl_node"]  # pauses execution here for HITL
#     )


from langgraph.graph import StateGraph, END, START
from agent.state import AgentState
from agent.nodes import llm_node


def build_graph():
    """
    Constructs and compiles the LangGraph state machine.
    compile() validates the graph and returns a runnable.
    """
    graph = StateGraph(AgentState)
    
    # Register nodes — name → async function
    graph.add_node("llm_node", llm_node)
    
    # Define edges — control flow
    graph.add_edge(START, "llm_node")
    graph.add_edge("llm_node", END)
    
    # compile() locks the graph — no more changes after this
    return graph.compile()


# Module-level singleton — build once, reuse across requests
agent_graph = build_graph()