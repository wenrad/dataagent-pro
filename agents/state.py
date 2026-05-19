from typing import TypedDict, Annotated, List, Dict, Any, Optional
import operator

class PipelineState(TypedDict):
    # ── Données brutes extraites ──
    raw_api_data: List[Dict[str, Any]]
    raw_csv_data: List[Dict[str, Any]]
    raw_gcs_data: List[Dict[str, Any]]

    # ── Données nettoyées ──
    cleaned_data: List[Dict[str, Any]]

    # ── Statut de chaque étape ──
    extraction_status: Annotated[List[str], operator.add]
    cleaning_status: str
    loading_status: str

    # ── Logs du pipeline ──
    logs: Annotated[List[str], operator.add]

    # ── Erreurs ──
    errors: Annotated[List[str], operator.add]

    # ── Résumé final ──
    summary: str