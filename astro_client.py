# astro_client.py
import asyncio
import os
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

# Load environment variables
load_dotenv()


async def main():
    """
    Main function to run the LangGraph agent with MCP tools.
    Connects to the astro_server and creates an agent that can answer horoscope questions.
    """
    try:
        # Point this to the full path of your astro_server.py
        server_params = StdioServerParameters(
            command="python",
            args=["/Users/ashimamangla/AI_Makerspace/code/AIE8-MCP-Session/astro_server.py"],
        )

        print("🚀 Starting MCP Astro Client...")
        print("=" * 60)

        # Start the MCP client session
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                # Initialize connection
                await session.initialize()
                print("✅ Connected to MCP Astro Server")

                # Load all available tools from the astro_server
                tools = await load_mcp_tools(session)
                print(f"🔧 Loaded {len(tools)} tools: {[t.name for t in tools]}")
                print("=" * 60)

                # Create ChatOpenAI model
                llm = ChatOpenAI(
                    model="gpt-4o-mini",  # Using gpt-4o-mini for cost efficiency
                    temperature=0.7,
                    api_key=os.getenv("OPENAI_API_KEY")
                )

                # Create a LangGraph ReAct agent with the MCP tools
                agent = create_react_agent(llm, tools)

                # Example queries aligned with available tools
                queries = [
                    "What's today's horoscope for Leo?",
                    "Can you tell me the mood for Aries today?",
                    "What about tomorrow's horoscope for Gemini?",
                ]

                # Run queries
                for i, query in enumerate(queries, 1):
                    print(f"\n🔮 Query {i}: {query}")
                    print("-" * 60)
                    
                    try:
                        # Invoke the agent
                        agent_response = await agent.ainvoke({"messages": [query]})
                        
                        # Extract the final message from the agent response
                        final_message = agent_response["messages"][-1].content
                        print(f"✨ Response:\n{final_message}")
                        
                    except Exception as e:
                        print(f"❌ Error processing query: {e}")
                    
                    print("-" * 60)

                print("\n✅ All queries completed!")

    except FileNotFoundError:
        print("❌ Error: astro_server.py not found at the specified path")
    except ConnectionError as e:
        print(f"❌ Connection error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
