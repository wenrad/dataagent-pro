from mcp.server.fastmcp import FastMCP
from google.cloud import bigquery
from dotenv import load_dotenv
import os

load_dotenv()

mcp = FastMCP("BigQuery Server")
client = bigquery.Client(project=os.getenv("BIGQUERY_PROJECT_ID"))
PROJECT_ID = os.getenv("BIGQUERY_PROJECT_ID")

@mcp.tool()
def query_bigquery(query: str) -> str:
    """
    Exécute une requête SQL sur BigQuery et retourne les résultats.
    Utilise cet outil pour toute question sur des données en base de données.
    Le projet BigQuery est : noted-flash-481514-b9
    Les datasets disponibles sont : demo_dataset
    Les tables disponibles sont : demo_dataset.employes, demo_dataset.weather_data, demo_dataset.employees_data
    """
    try:
        job = client.query(query)
        results = job.result()
        rows = [dict(row) for row in results]
        if not rows:
            return "Aucun résultat."
        return str(rows[:10])
    except Exception as e:
        return f"Erreur BigQuery : {str(e)}"

@mcp.tool()
def list_tables() -> str:
    """
    Liste tous les datasets et tables disponibles dans BigQuery.
    Utilise cet outil quand l'utilisateur veut savoir ce qui existe dans BigQuery.
    """
    try:
        result = []
        datasets = list(client.list_datasets())
        for dataset in datasets:
            tables = list(client.list_tables(dataset.dataset_id))
            for table in tables:
                result.append(f"{dataset.dataset_id}.{table.table_id}")
        return f"Tables disponibles dans {PROJECT_ID}:\n" + "\n".join(result)
    except Exception as e:
        return f"Erreur : {str(e)}"

if __name__ == "__main__":
    mcp.run(transport="stdio")