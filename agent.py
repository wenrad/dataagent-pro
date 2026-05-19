from langgraph.graph import StateGraph, END
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from dotenv import load_dotenv
from typing import TypedDict, Annotated
import operator
import os
import asyncio

load_dotenv()

# ── 1. État du graph ──
class AgentState(TypedDict):
    messages: Annotated[list, operator.add]

# ── 2. LLM ──
llm = ChatAnthropic(
    model="claude-haiku-4-5-20251001",
    api_key=os.getenv("ANTHROPIC_API_KEY")
)

# ── 3. Configuration MCP Servers custom ──
mcp_config = {
    "weather": {
        "command": "python3",
        "args": ["mcp_servers/weather_server.py"],
        "transport": "stdio"
    },
    "files": {
        "command": "python3",
        "args": ["mcp_servers/file_server.py"],
        "transport": "stdio"
    },
    "bigquery": {
        "command": "python3",
        "args": ["mcp_servers/bigquery_server.py"],
        "transport": "stdio"
    }
}

# ── 4. Fonction principale ──
async def run_agent(question: str) -> str:
    client = MultiServerMCPClient(mcp_config)
    tools = await client.get_tools()
    llm_with_tools = llm.bind_tools(tools)

    def agent_node(state: AgentState):
        response = llm_with_tools.invoke(state["messages"])
        return {"messages": [response]}

    async def tools_node(state: AgentState):
        last_message = state["messages"][-1]
        tool_results = []
        tool_map = {tool.name: tool for tool in tools}

        for tool_call in last_message.tool_calls:
            tool = tool_map[tool_call["name"]]
            result = await tool.ainvoke(tool_call["args"])
            tool_results.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_call["id"]
                )
            )
        return {"messages": tool_results}

    def should_continue(state: AgentState):
        last_message = state["messages"][-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        return END

    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tools_node)
    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue)
    graph.add_edge("tools", "agent")
    app = graph.compile()

    result = await app.ainvoke({
        "messages": [HumanMessage(content=question)]
    })
    return result["messages"][-1].content

# ── 5. Test ──
if __name__ == "__main__":
    response = asyncio.run(run_agent("Quelle est la météo à Paris ?"))
    print(response)