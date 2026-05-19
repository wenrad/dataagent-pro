from google.cloud import storage
from datetime import datetime
import pandas as pd
import io
import os
from dotenv import load_dotenv
from agents.state import PipelineState

load_dotenv()

GCS_BUCKET = os.getenv("GCS_BUCKET", "")
GCS_FILE = os.getenv("GCS_FILE", "data/sample_gcs.csv")

async def extractor_gcs_node(state: PipelineState) -> dict:
    """Agent qui extrait les données depuis Google Cloud Storage"""
    print("☁️ Agent GCS : début extraction...")
    logs = [f"[{datetime.now().isoformat()}] Agent GCS démarré"]

    try:
        if not GCS_BUCKET:
            raise ValueError("GCS_BUCKET non configuré dans .env")

        client = storage.Client()
        bucket = client.bucket(GCS_BUCKET)
        blob = bucket.blob(GCS_FILE)

        # Télécharge le fichier en mémoire
        content = blob.download_as_bytes()
        df = pd.read_csv(io.BytesIO(content))

        # Ajout metadata
        df["source"] = "gcs"
        df["extracted_at"] = datetime.now().isoformat()

        data = df.to_dict(orient="records")
        logs.append(f"[{datetime.now().isoformat()}] Agent GCS : {len(data)} lignes extraites")
        print(f"✅ Agent GCS : {len(data)} lignes extraites")

        return {
            "raw_gcs_data": data,
            "extraction_status": [f"gcs:success:{len(data)}"],
            "logs": logs,
            "errors": []
        }

    except Exception as e:
        print(f"❌ Agent GCS erreur : {e}")
        return {
            "raw_gcs_data": [],
            "extraction_status": ["gcs:failed"],
            "logs": logs,
            "errors": [f"Agent GCS failed: {str(e)}"]
        }