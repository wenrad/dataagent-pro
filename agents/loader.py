from google.cloud import bigquery
from datetime import datetime
import os
from dotenv import load_dotenv
from agents.state import PipelineState

load_dotenv()

PROJECT_ID = os.getenv("BIGQUERY_PROJECT_ID")
DATASET_ID = "demo_dataset"
TABLE_API = "weather_data"
TABLE_EMPLOYEES = "employees_data"

def get_or_create_table(client, table_ref, schema):
    """Crée la table si elle n'existe pas"""
    try:
        client.get_table(table_ref)
        print(f"  📋 Table {table_ref} existe déjà")
    except Exception:
        table = bigquery.Table(table_ref, schema=schema)
        client.create_table(table)
        print(f"  ✅ Table {table_ref} créée")

async def loader_node(state: PipelineState) -> dict:
    """Agent qui charge les données nettoyées dans BigQuery"""
    print("🗄️ Agent Stockage : début chargement BigQuery...")
    logs = [f"[{datetime.now().isoformat()}] Agent Stockage démarré"]

    try:
        if not state.get("cleaned_data"):
            raise ValueError("Aucune donnée nettoyée à charger !")

        client = bigquery.Client(project=PROJECT_ID)
        cleaned_data = state["cleaned_data"]

        # Sépare les données par source
        api_data = [r for r in cleaned_data if r.get("source") == "api"]
        employee_data = [r for r in cleaned_data if r.get("source") in ["csv", "gcs"]]

        total_loaded = 0

        # ── Charge les données météo ──
        if api_data:
            schema_api = [
                bigquery.SchemaField("source", "STRING"),
                bigquery.SchemaField("city", "STRING"),
                bigquery.SchemaField("temperature_c", "INTEGER"),
                bigquery.SchemaField("humidity", "INTEGER"),
                bigquery.SchemaField("weather_desc", "STRING"),
                bigquery.SchemaField("extracted_at", "STRING"),
                bigquery.SchemaField("cleaned_at", "STRING"),
            ]

            table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_API}"
            get_or_create_table(client, table_ref, schema_api)

            # Charge via load_table
            import json, io
            json_data = "\n".join([json.dumps(r) for r in api_data])
            job_config = bigquery.LoadJobConfig(
                source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
                write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
                schema=schema_api
            )
            job = client.load_table_from_file(
                io.BytesIO(json_data.encode()),
                table_ref,
                job_config=job_config
            )
            job.result()
            total_loaded += len(api_data)
            logs.append(f"Météo : {len(api_data)} lignes chargées dans {TABLE_API}")
            print(f"  ✅ {len(api_data)} lignes météo → BigQuery")

        # ── Charge les données employés ──
        if employee_data:
            schema_emp = [
                bigquery.SchemaField("source", "STRING"),
                bigquery.SchemaField("nom", "STRING"),
                bigquery.SchemaField("age", "INTEGER"),
                bigquery.SchemaField("ville", "STRING"),
                bigquery.SchemaField("salaire", "FLOAT"),
                bigquery.SchemaField("departement", "STRING"),
                bigquery.SchemaField("extracted_at", "STRING"),
                bigquery.SchemaField("cleaned_at", "STRING"),
            ]

            table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_EMPLOYEES}"
            get_or_create_table(client, table_ref, schema_emp)

            # Filtre uniquement les champs du schema
            schema_fields = [f.name for f in schema_emp]
            filtered_data = [
                {k: v for k, v in r.items() if k in schema_fields}
                for r in employee_data
            ]

            import json, io
            json_data = "\n".join([json.dumps(r) for r in filtered_data])
            job_config = bigquery.LoadJobConfig(
                source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
                write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
                schema=schema_emp
            )
            job = client.load_table_from_file(
                io.BytesIO(json_data.encode()),
                table_ref,
                job_config=job_config
            )
            job.result()
            total_loaded += len(employee_data)
            logs.append(f"Employés : {len(employee_data)} lignes chargées dans {TABLE_EMPLOYEES}")
            print(f"  ✅ {len(employee_data)} lignes employés → BigQuery")

        summary = f"""
✅ Pipeline terminé avec succès !
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 Sources extraites  : API, CSV, GCS
🧹 Lignes nettoyées   : {len(cleaned_data)}
🗄️  Lignes chargées   : {total_loaded}
📋 Tables BigQuery    : {TABLE_API}, {TABLE_EMPLOYEES}
⏱️  Terminé à         : {datetime.now().isoformat()}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        """

        print(summary)
        logs.append(f"[{datetime.now().isoformat()}] Chargement terminé : {total_loaded} lignes")

        return {
            "loading_status": f"success:{total_loaded}",
            "summary": summary,
            "logs": logs,
            "errors": []
        }

    except Exception as e:
        print(f"❌ Agent Stockage erreur : {e}")
        return {
            "loading_status": "failed",
            "summary": f"❌ Pipeline échoué : {str(e)}",
            "logs": logs,
            "errors": [f"Agent Stockage failed: {str(e)}"]
        }