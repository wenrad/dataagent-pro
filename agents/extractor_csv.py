import pandas as pd
from datetime import datetime
from agents.state import PipelineState

CSV_PATH = "data/sample.csv"

async def extractor_csv_node(state: PipelineState) -> dict:
    """Agent qui extrait les données depuis un fichier CSV"""
    print("📊 Agent CSV : début extraction...")
    logs = [f"[{datetime.now().isoformat()}] Agent CSV démarré"]

    try:
        df = pd.read_csv(CSV_PATH)

        # Ajout metadata
        df["source"] = "csv"
        df["extracted_at"] = datetime.now().isoformat()

        data = df.to_dict(orient="records")
        logs.append(f"[{datetime.now().isoformat()}] Agent CSV : {len(data)} lignes extraites")
        print(f"✅ Agent CSV : {len(data)} lignes extraites")

        return {
            "raw_csv_data": data,
            "extraction_status": [f"csv:success:{len(data)}"],
            "logs": logs,
            "errors": []
        }

    except Exception as e:
        print(f"❌ Agent CSV erreur : {e}")
        return {
            "raw_csv_data": [],
            "extraction_status": ["csv:failed"],
            "logs": logs,
            "errors": [f"Agent CSV failed: {str(e)}"]
        }