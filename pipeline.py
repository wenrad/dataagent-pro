import asyncio
from langgraph.graph import StateGraph, END
from agents.state import PipelineState
from agents.extractor_api import extractor_api_node
from agents.extractor_csv import extractor_csv_node
from agents.extractor_gcs import extractor_gcs_node
from agents.cleaner import cleaner_node
from agents.loader import loader_node
from datetime import datetime

# ── Node parallèle : lance les 3 extracteurs en même temps ──
async def extraction_parallel_node(state: PipelineState) -> dict:
    """Lance les 3 extracteurs en parallèle"""
    print("\n🚀 Lancement extraction parallèle...")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    results = await asyncio.gather(
        extractor_api_node(state),
        extractor_csv_node(state),
        extractor_gcs_node(state),
        return_exceptions=True
    )

    merged = {
        "raw_api_data": [],
        "raw_csv_data": [],
        "raw_gcs_data": [],
        "extraction_status": [],
        "logs": [],
        "errors": []
    }

    for result in results:
        if isinstance(result, Exception):
            merged["errors"].append(str(result))
        else:
            # Merge listes
            for key in ["extraction_status", "logs", "errors"]:
                if result.get(key):
                    merged[key].extend(
                        result[key] if isinstance(result[key], list) else [result[key]]
                    )
            # Merge données — seulement si non None et non vide
            for key in ["raw_api_data", "raw_csv_data", "raw_gcs_data"]:
                if result.get(key) is not None and len(result.get(key, [])) > 0:
                    merged[key] = result[key]

    total = (
        len(merged["raw_api_data"]) +
        len(merged["raw_csv_data"]) +
        len(merged["raw_gcs_data"])
    )
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"✅ Extraction terminée : {total} lignes au total")
    return merged

# ── Condition : continuer ou arrêter si erreur critique ──
def should_continue_after_extraction(state: PipelineState) -> str:
    # Vérifie directement les données plutôt que les statuts
    has_data = (
        (state.get("raw_api_data") and len(state["raw_api_data"]) > 0) or
        (state.get("raw_csv_data") and len(state["raw_csv_data"]) > 0) or
        (state.get("raw_gcs_data") and len(state["raw_gcs_data"]) > 0)
    )
    
    if has_data:
        print("✅ Données disponibles → nettoyage")
        return "clean"
    
    print("❌ Toutes les extractions ont échoué !")
    return "end"

# ── Construction du graph ──
def build_pipeline():
    graph = StateGraph(PipelineState)

    # Nodes
    graph.add_node("extraction", extraction_parallel_node)
    graph.add_node("cleaning", cleaner_node)
    graph.add_node("loading", loader_node)

    # Edges
    graph.set_entry_point("extraction")
    graph.add_conditional_edges(
        "extraction",
        should_continue_after_extraction,
        {
            "clean": "cleaning",
            "end": END
        }
    )
    graph.add_edge("cleaning", "loading")
    graph.add_edge("loading", END)

    return graph.compile()

# ── Fonction principale ──
async def run_pipeline() -> dict:
    print("\n" + "═"*40)
    print("  🤖 PIPELINE MULTI-AGENTS DÉMARRÉ")
    print("═"*40)
    print(f"  ⏱️  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("═"*40)

    pipeline = build_pipeline()

    initial_state = PipelineState(
        raw_api_data=[],
        raw_csv_data=[],
        raw_gcs_data=[],
        cleaned_data=[],
        extraction_status=[],
        cleaning_status="",
        loading_status="",
        logs=[],
        errors=[],
        summary=""
    )

    result = await pipeline.ainvoke(initial_state)

    print("\n" + "═"*40)
    print("  📋 RÉSUMÉ FINAL")
    print("═"*40)
    print(result.get("summary", "Pipeline terminé"))
    if result.get("errors"):
        print("\n⚠️  Erreurs rencontrées :")
        for error in result["errors"]:
            print(f"  - {error}")

    # Retourne le state complet (dict) pas juste le summary
    return result

# ── Test direct ──
if __name__ == "__main__":
    asyncio.run(run_pipeline())