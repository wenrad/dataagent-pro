from langchain.tools import tool
import pandas as pd

@tool
def file_tool(question: str) -> str:
    """
    Lit un fichier CSV et répond à une question sur son contenu.
    Utilise cet outil quand l'utilisateur pose une question sur un fichier.
    """
    try:
        df = pd.read_csv("data/sample.csv")
        summary = df.describe().to_string()
        sample = df.head(5).to_string()
        return f"Résumé statistique:\n{summary}\n\nAperçu des données:\n{sample}"
    except Exception as e:
        return f"Erreur fichier : {str(e)}"