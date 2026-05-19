import aiohttp
import asyncio
from datetime import datetime
from agents.state import PipelineState

CITIES = ["Paris", "London", "New York"]

async def fetch_weather(session: aiohttp.ClientSession, city: str) -> dict:
    """Fetch météo pour une ville"""
    try:
        url = f"https://wttr.in/{city}?format=j1"
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
            data = await response.json()
            current = data["current_condition"][0]
            return {
                "source": "api",
                "city": city,
                "temperature_c": int(current["temp_C"]),
                "humidity": int(current["humidity"]),
                "weather_desc": current["weatherDesc"][0]["value"],
                "extracted_at": datetime.now().isoformat()
            }
    except Exception as e:
        return {
            "source": "api",
            "city": city,
            "error": str(e),
            "extracted_at": datetime.now().isoformat()
        }

async def extractor_api_node(state: PipelineState) -> dict:
    """Agent qui extrait les données météo depuis une API REST"""
    print("🌤️ Agent API : début extraction...")
    logs = [f"[{datetime.now().isoformat()}] Agent API démarré"]

    try:
        async with aiohttp.ClientSession() as session:
            # Extraction parallèle pour toutes les villes
            tasks = [fetch_weather(session, city) for city in CITIES]
            results = await asyncio.gather(*tasks)

        data = [r for r in results if "error" not in r]
        errors = [r for r in results if "error" in r]

        logs.append(f"[{datetime.now().isoformat()}] Agent API : {len(data)} villes extraites")
        print(f"✅ Agent API : {len(data)} villes extraites")

        return {
            "raw_api_data": data,
            "extraction_status": [f"api:success:{len(data)}"],
            "logs": logs,
            "errors": [f"API error {e['city']}: {e['error']}" for e in errors]
        }

    except Exception as e:
        print(f"❌ Agent API erreur : {e}")
        return {
            "raw_api_data": [],
            "extraction_status": ["api:failed"],
            "logs": logs,
            "errors": [f"Agent API failed: {str(e)}"]
        }