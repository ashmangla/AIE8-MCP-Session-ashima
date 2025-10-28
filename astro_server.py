# astro_server.py
from mcp.server.fastmcp import FastMCP
import requests

mcp = FastMCP("Astrology")

AZTRO_URL = "https://aztro.sameerkumar.website/"

def fetch_horoscope(sign: str, day: str = "today") -> dict:
    """Internal helper to call the Aztro API."""
    params = {"sign": sign.lower(), "day": day.lower()}
    resp = requests.post(AZTRO_URL, params=params)
    resp.raise_for_status()
    return resp.json()

@mcp.tool()
def daily_horoscope(sign: str, day: str = "today") -> str:
    """
    Get the daily horoscope for a zodiac sign.
    Valid days: 'yesterday', 'today', 'tomorrow'
    """
    data = fetch_horoscope(sign, day)
    return (
        f"♈ Horoscope for {sign.capitalize()} ({day.capitalize()}):\n"
        f"{data.get('description', 'No description available.')}\n\n"
        f"Mood: {data.get('mood', 'N/A')}\n"
        f"Color: {data.get('color', 'N/A')}\n"
        f"Lucky Number: {data.get('lucky_number', 'N/A')}\n"
        f"Lucky Time: {data.get('lucky_time', 'N/A')}"
    )

@mcp.tool()
def quick_mood(sign: str) -> str:
    """Get only today's mood for the given zodiac sign."""
    data = fetch_horoscope(sign, "today")
    return f"🌞 Today's mood for {sign.capitalize()}: {data.get('mood', 'No mood available.')}"

if __name__ == "__main__":
    import uvicorn
    # For SSE transport
    app = mcp.sse_app()
    uvicorn.run(app, host="127.0.0.1", port=8000)
