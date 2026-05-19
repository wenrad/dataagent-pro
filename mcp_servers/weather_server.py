from mcp.server.fastmcp import FastMCP
import requests

mcp = FastMCP("Weather Server")

@mcp.tool()
def get_weather(city: str) -> str:
    """
    Récupère la météo actuelle d'une ville.
    Utilise cet outil pour toute question sur la météo.
    """
    try:
        url = f"https://wttr.in/{city}?format=3"
        response = requests.get(url, timeout=5)
        return response.text
    except Exception as e:
        return f"Erreur météo : {str(e)}"

if __name__ == "__main__":
    mcp.run(transport="stdio")