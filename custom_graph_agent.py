#!/usr/bin/env python3
"""
Custom LangGraph Implementation with Explicit Node Flow

This shows how to build a custom agent graph instead of using create_react_agent()
- Full control over the flow
- Explicit state management
- Custom routing logic
- Better for production and showcasing
"""
import asyncio
import os
from typing import Annotated, TypedDict, Literal
from dotenv import load_dotenv

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

# Load environment variables
load_dotenv()


# ============================================================================
# 1. Define State Schema
# ============================================================================
class AgentState(TypedDict):
    """
    State schema for our agent graph.
    
    This defines what data flows through the graph at each step.
    """
    messages: Annotated[list, add_messages]  # Conversation history


# ============================================================================
# 2. Create Agent Node
# ============================================================================
def create_agent_node(llm_with_tools):
    """
    Creates the agent node that decides what to do next.
    
    The agent can either:
    - Call a tool (if needed)
    - Return a final answer (if done)
    """
    def call_agent(state: AgentState) -> AgentState:
        """
        Agent reasoning step - decides whether to use tools or respond.
        """
        messages = state["messages"]
        
        # Call the LLM with tool binding
        response = llm_with_tools.invoke(messages)
        
        # Return updated state with agent's response
        return {"messages": [response]}
    
    return call_agent


# ============================================================================
# 3. Define Conditional Edge Logic
# ============================================================================
def should_continue(state: AgentState) -> Literal["tools", "end"]:
    """
    Conditional routing: Should we call tools or are we done?
    
    This is the key decision point in the graph:
    - If agent wants to use a tool → route to "tools" node
    - If agent has final answer → route to END
    """
    messages = state["messages"]
    last_message = messages[-1]
    
    # Check if the agent wants to call any tools
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"  # Route to tools node
    
    # No tools needed - we're done
    return "end"  # Route to END


# ============================================================================
# 4. Build the Graph
# ============================================================================
async def create_custom_graph(server_params):
    """
    Build a custom LangGraph with explicit nodes and edges.
    
    Graph Flow:
    START → agent → [conditional]
                      ├─ tools → agent (loop back)
                      └─ end → END
    
    Returns: (graph, session) - session must stay alive!
    """
    print("🚀 Building Custom LangGraph...")
    print("=" * 70)
    
    # Enter contexts but keep them open
    stdio_ctx = stdio_client(server_params)
    read, write = await stdio_ctx.__aenter__()
    
    session_ctx = ClientSession(read, write)
    session = await session_ctx.__aenter__()
    
    await session.initialize()
    print("✅ Connected to MCP server\n")
    
    # Load tools from MCP
    tools = await load_mcp_tools(session)
    print(f"🔧 Loaded {len(tools)} tools:")
    for tool in tools:
        print(f"   • {tool.name}")
    print()
    
    # Create LLM with tools bound
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
    llm_with_tools = llm.bind_tools(tools)
    
    # Initialize the graph
    graph_builder = StateGraph(AgentState)
    
    # Add nodes
    print("📊 Building graph structure...")
    graph_builder.add_node("agent", create_agent_node(llm_with_tools))
    graph_builder.add_node("tools", ToolNode(tools))
    
    # Add edges
    graph_builder.add_edge(START, "agent")  # Start with agent
    
    # Add conditional edge from agent
    graph_builder.add_conditional_edges(
        "agent",
        should_continue,  # Decision function
        {
            "tools": "tools",  # If tools needed, go to tools node
            "end": END          # If done, go to END
        }
    )
    
    # After tools execute, always go back to agent
    graph_builder.add_edge("tools", "agent")
    
    # Compile the graph
    graph = graph_builder.compile()
    
    print("✅ Graph compiled successfully!\n")
    print("📊 Graph Structure:")
    print("   START → agent → [conditional]")
    print("                     ├─ tools → agent (loop)")
    print("                     └─ end → END")
    print("=" * 70)
    
    # Store contexts for cleanup later
    async def cleanup():
        await session_ctx.__aexit__(None, None, None)
        await stdio_ctx.__aexit__(None, None, None)
    
    return graph, cleanup  # Return cleanup function


# ============================================================================
# 5. Helper Function to Query the Graph
# ============================================================================
async def query_graph(graph, question: str, show_steps: bool = False):
    """
    Query the custom graph and display results.
    
    Args:
        graph: The compiled LangGraph
        question: User's query
        show_steps: If True, show intermediate steps
    """
    print(f"\n💬 User: {question}")
    print("-" * 70)
    
    try:
        # Invoke the graph with initial state
        initial_state = {"messages": [HumanMessage(content=question)]}
        
        if show_steps:
            print("\n🔍 Execution Steps:")
            step = 1
            async for event in graph.astream(initial_state):
                print(f"\n   Step {step}: {list(event.keys())[0]}")
                step += 1
        
        # Get final result
        final_state = await graph.ainvoke(initial_state)
        
        # Extract final answer
        final_message = final_state["messages"][-1]
        final_answer = final_message.content
        
        print(f"\n🤖 Agent: {final_answer}")
        print("=" * 70)
        
        return final_answer
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("=" * 70)
        return None


# ============================================================================
# 6. Main Demo Function
# ============================================================================
async def main():
    """
    Main demo showing the custom graph in action.
    """
    print("\n" + "=" * 70)
    print("🎮 CUSTOM LANGGRAPH AGENT DEMO")
    print("=" * 70 + "\n")
    
    # Server params
    server_params = StdioServerParameters(
        command="python",
        args=["/Users/ashimamangla/AI_Makerspace/code/AIE8-MCP-Session/server.py"],
    )
    
    # Create the custom graph (keep session alive!)
    graph, cleanup = await create_custom_graph(server_params)
    
    try:
        # Run tests
        test_queries = [
            ("🎲 Game Query", "Roll 3d6 dice for me"),
            ("🔮 Fortune Query", "Give me a fortune cookie message"),
            ("🌐 Search Query", "Search the web for LangGraph news"),
        ]
        
        print("\n" + "=" * 70)
        print("🧪 RUNNING TEST QUERIES")
        print("=" * 70)
        
        for i, (category, query) in enumerate(test_queries, 1):
            print(f"\n{'='*70}")
            print(f"Test {i}: {category}")
            print('='*70)
            
            # Show execution steps for the first query
            show_steps = (i == 1)
            await query_graph(graph, query, show_steps=show_steps)
        
        print("\n" + "=" * 70)
        print("✅ DEMO COMPLETED!")
        print("=" * 70)
        print("\n💡 Key Benefits of Custom Graph:")
        print("   ✅ Full control over execution flow")
        print("   ✅ Explicit state management")
        print("   ✅ Custom routing logic")
        print("   ✅ Better debugging visibility")
        print("   ✅ Production-ready architecture")
        print("=" * 70 + "\n")
    finally:
        await cleanup()  # Clean up connections


if __name__ == "__main__":
    asyncio.run(main())

