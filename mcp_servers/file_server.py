from mcp.server.fastmcp import FastMCP
import pandas as pd
import os

mcp = FastMCP("File Server")

# Chemin absolu basé sur l'emplacement du script
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

@mcp.tool()
def analyze_csv(question: str) -> str:
    """
    Lit et analyse le fichier CSV data/sample.csv.
    Utilise cet outil pour toute question sur les données des employés.
    Le fichier contient : nom, age, ville, salaire
    Exemples de questions : salaire maximum, moyenne des ages, nombre d'employés par ville
    """
    try:
        filepath = os.path.join(BASE_DIR, "data", "sample.csv")
        df = pd.read_csv(filepath)

        summary = df.describe().to_string()
        sample = df.to_string()

        return f"""
Fichier : data/sample.csv
Colonnes : {list(df.columns)}
Nombre de lignes : {len(df)}

Données complètes :
{sample}

Statistiques :
{summary}
        """
    except Exception as e:
        return f"Erreur fichier : {str(e)} | Chemin tenté : {os.path.join(BASE_DIR, 'data', 'sample.csv')}"

if __name__ == "__main__":
    mcp.run(transport="stdio")