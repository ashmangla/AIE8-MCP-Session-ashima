import asyncio
import os
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

load_dotenv()

async def test():
    # Multi-server with DIFFERENT transports
    client = MultiServerMCPClient({
        "game_server": {
            "command": "python",
            "args": ["/Users/ashimamangla/AI_Makerspace/code/AIE8-MCP-Session/server.py"],
            "transport": "stdio"
        },
        "astro_server": {
            "url": "http://127.0.0.1:8000/sse",
            "transport": "sse"
        }
    })
    
    print("🚀 Loading tools from both servers...")
    tools = await client.get_tools()
    print(f"✅ Loaded {len(tools)} tools total")
    
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
    agent = create_react_agent(llm, tools)
    
    # Test both servers
    print("\n🎲 Testing game server (stdio)...")
    r1 = await agent.ainvoke({"messages": ["Roll 2d6"]})
    print(f"Response: {r1['messages'][-1].content[:100]}...")
    
    print("\n🔮 Testing astro server (HTTP)...")
    r2 = await agent.ainvoke({"messages": ["What's the horoscope for Leo?"]})
    print(f"Response: {r2['messages'][-1].content[:100]}...")
    
    print("\n✅ Multi-server works!")

if __name__ == "__main__":
    asyncio.run(test())

