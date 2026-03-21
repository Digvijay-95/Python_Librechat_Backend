# mcp/host.py — using the official mcp Python SDK
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_core.tools import StructuredTool

async def load_mcp_tools(server_command: list[str]) -> list[StructuredTool]:
    server_params = StdioServerParameters(command=server_command[0], args=server_command[1:])
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools_result = await session.list_tools()
            
            lc_tools = []
            for tool in tools_result.tools:
                # Convert MCP tool schema → LangChain StructuredTool
                lc_tools.append(StructuredTool.from_function(
                    func=make_tool_caller(session, tool.name),
                    name=tool.name,
                    description=tool.description,
                    args_schema=mcp_schema_to_pydantic(tool.inputSchema)
                ))
            return lc_tools