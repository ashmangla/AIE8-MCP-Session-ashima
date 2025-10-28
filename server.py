from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from tavily import TavilyClient
import os
from dice_roller import DiceRoller
from card_shuffler import CardShuffler
from magic_ball import Magic8Ball
from fortune_cookie import FortuneCookie

load_dotenv()

mcp = FastMCP("mcp-server")
client = TavilyClient(os.getenv("TAVILY_API_KEY"))

# ------------------------------------------------------------
# 🌐 Tavily Web Search Tool
# ------------------------------------------------------------
@mcp.tool()
def web_search(query: str) -> str:
    """Search the web for information about the given query"""
    search_results = client.get_search_context(query=query)
    return search_results

# ------------------------------------------------------------
# 🎲 Dice Roller Tool
# ------------------------------------------------------------
@mcp.tool()
def roll_dice(notation: str, num_rolls: int = 1) -> str:
    """Roll the dice with the given notation"""
    roller = DiceRoller(notation, num_rolls)
    return str(roller)


# ------------------------------------------------------------
# 🃏 Card Shuffler Tool
# ------------------------------------------------------------
@mcp.tool()
def shuffle_cards(
    num_decks: int = 1,
    include_jokers: bool = False,
    draw_count: int = 0,
    num_shuffles: int = 1,
    seed: int | None = None
) -> str:
    """Shuffle one or more decks of cards and optionally draw a subset"""
    shuffler = CardShuffler(
        num_decks=num_decks,
        include_jokers=include_jokers,
        draw_count=draw_count,
        num_shuffles=num_shuffles,
        seed=seed
    )
    return str(shuffler)    


# ------------------------------------------------------------
# 🎱 Magic 8-Ball Tool
# ------------------------------------------------------------
@mcp.tool()
def magic_8ball(question: str) -> str:
    """Ask the magic 8-ball a question."""
    return str(Magic8Ball(question))

# ------------------------------------------------------------
# 🥠 Fortune Cookie Tool
# ------------------------------------------------------------
@mcp.tool()
def fortune_cookie() -> str:
    """Crack open a digital fortune cookie for a random message."""
    return str(FortuneCookie())


if __name__ == "__main__":
    mcp.run(transport="stdio")