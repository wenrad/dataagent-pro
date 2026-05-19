import pandas as pd
from datetime import datetime
from agents.state import PipelineState

def clean_simple(df: pd.DataFrame) -> pd.DataFrame:
    """Nettoyage simple : doublons et valeurs nulles"""
    initial_count = len(df)
    df = df.drop_duplicates()
    df = df.dropna(how='all')
    print(f"  🧹 Nettoyage simple : {initial_count} → {len(df)} lignes")
    return df

def clean_advanced_api(df: pd.DataFrame) -> pd.DataFrame:
    """Nettoyage avancé données météo"""
    if 'temperature_c' in df.columns:
        df = df[df['temperature_c'].between(-50, 60)]
    if 'humidity' in df.columns:
        df = df[df['humidity'].between(0, 100)]
    if 'city' in df.columns:
        df['city'] = df['city'].str.strip().str.title()
    df['cleaned_at'] = datetime.now().isoformat()
    print(f"  ✨ Nettoyage API : {len(df)} lignes valides")
    return df

def clean_advanced_employees(df: pd.DataFrame) -> pd.DataFrame:
    """Nettoyage avancé données employés"""
    if 'salaire' in df.columns:
        df = df[df['salaire'] > 0]
        df['salaire'] = df['salaire'].astype(float)
    if 'age' in df.columns:
        df = df[df['age'].between(18, 100)]
        df['age'] = df['age'].astype(int)
    for col in ['nom', 'ville', 'departement']:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.title()
    df['cleaned_at'] = datetime.now().isoformat()
    print(f"  ✨ Nettoyage employés : {len(df)} lignes valides")
    return df

async def cleaner_node(state: PipelineState) -> dict:
    """Agent qui nettoie et valide toutes les données extraites"""
    print("🧹 Agent Nettoyage : début...")
    logs = [f"[{datetime.now().isoformat()}] Agent Nettoyage démarré"]

    try:
        cleaned_all = []

        # ── Nettoyage données API ──
        if state.get("raw_api_data"):
            df_api = pd.DataFrame(state["raw_api_data"])
            df_api = clean_simple(df_api)
            df_api = clean_advanced_api(df_api)
            cleaned_all.extend(df_api.to_dict(orient="records"))
            logs.append(f"API : {len(df_api)} lignes nettoyées")

        # ── Nettoyage données CSV + GCS ──
        employee_data = []
        if state.get("raw_csv_data"):
            employee_data.extend(state["raw_csv_data"])
        if state.get("raw_gcs_data"):
            employee_data.extend(state["raw_gcs_data"])

        if employee_data:
            df_emp = pd.DataFrame(employee_data)
            df_emp = clean_simple(df_emp)
            df_emp = clean_advanced_employees(df_emp)
            cleaned_all.extend(df_emp.to_dict(orient="records"))
            logs.append(f"Employés : {len(df_emp)} lignes nettoyées")

        logs.append(f"[{datetime.now().isoformat()}] Nettoyage terminé : {len(cleaned_all)} lignes")
        print(f"✅ Agent Nettoyage : {len(cleaned_all)} lignes prêtes")

        return {
            "cleaned_data": cleaned_all,
            "cleaning_status": f"success:{len(cleaned_all)}",
            "logs": logs,
            "errors": []
        }

    except Exception as e:
        print(f"❌ Agent Nettoyage erreur : {e}")
        return {
            "cleaned_data": [],
            "cleaning_status": "failed",
            "logs": logs,
            "errors": [f"Agent Nettoyage failed: {str(e)}"]
        }