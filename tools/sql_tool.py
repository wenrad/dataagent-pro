from langchain.tools import tool
from google.cloud import bigquery
from dotenv import load_dotenv
import os

load_dotenv()

client = bigquery.Client(project=os.getenv("BIGQUERY_PROJECT_ID"))

@tool
def bigquery_tool(query: str) -> str:
    """
    Exécute une requête SQL sur BigQuery et retourne les résultats.
    Utilise cet outil quand l'utilisateur pose une question sur des données SQL.
    """
    try:
        query_job = client.query(query)
        results = query_job.result()
        rows = [dict(row) for row in results]
        if not rows:
            return "Aucun résultat trouvé."
        return str(rows[:10])  # limite à 10 lignes
    except Exception as e:
        return f"Erreur BigQuery : {str(e)}"