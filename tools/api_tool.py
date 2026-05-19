from langchain.tools import tool
import requests

@tool
def api_tool(city: str) -> str:
    """
    Récupère la météo actuelle d'une ville via une API.
    Utilise cet outil quand l'utilisateur demande la météo d'une ville.
    """
    try:
        url = f"https://wttr.in/{city}?format=3"
        response = requests.get(url, timeout=5)
        return response.text
    except Exception as e:
        return f"Erreur API : {str(e)}"