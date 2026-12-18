"""
Main entry point for the Hospital Respiratory Ontology Application (Projet RCR).

Usage:
  python app.py              # Launch Web UI on http://127.0.0.1:8080
  python app.py --port 8085  # Launch Web UI on custom port
  python app.py --cli        # Run interactive CLI diagnostic & SPARQL demo
"""

from __future__ import annotations

import argparse
from src.ontology_manager import OntologyManager
from src.diagnostic_engine import DiagnosticEngine, PatientInput
from src.sparql_queries import PRESET_SPARQL_QUERIES
from src.web_app import run_server


def run_cli_demo() -> None:
    print("=" * 72)
    print("  MediOnto RCR — Ontologie Médicale Hospitalière (SNOMED CT)")
    print("=" * 72)
    om = OntologyManager()
    engine = DiagnosticEngine(om)
    metrics = om.get_metrics()
    print(
        f"Ontologie chargée : {metrics['total_classes']} classes | "
        f"{metrics['total_triples']} triplets RDF | "
        f"{metrics['snomed_mapped_concepts']} codes SNOMED CT\n"
    )

    print("--- 1. Raisonnement sur les patients hospitalisés (ABox) ---")
    for pat in om.patients:
        res = engine.diagnose(
            PatientInput(
                symptoms=pat["symptoms"],
                risk_factors=pat["risk_factors"],
                age=pat["age"],
                temperature=pat["temperature"],
                spo2=pat["spo2"],
                patient_name=pat["name"],
            )
        )
        top = res["differential_diagnoses"][0] if res["differential_diagnoses"] else None
        top_str = f"{top['label_fr']} ({top['confidence']}%)" if top else "N/A"
        meds = ", ".join(m["label_fr"] for m in res["recommended_medications"])
        print(f"• {pat['name']} ({pat['age']} ans, SpO2={pat['spo2']}%) -> Triage [{res['triage_level']}] | Top: {top_str} | Rx: {meds}")
        if res["contraindicated_medications"]:
            blocked = ", ".join(f"{m['label_fr']} ({m['reason']})" for m in res["contraindicated_medications"])
            print(f"  [!] Sécurité médicamenteuse : {blocked}")

    print("\n--- 2. Exécution des requêtes SPARQL prédéfinies ---")
    for q in PRESET_SPARQL_QUERIES:
        r = om.execute_sparql(q["query"])
        print(f"• {q['title']} -> {r['count']} résultat(s)")


def main() -> None:
    parser = argparse.ArgumentParser(description="MediOnto RCR — Hospital Respiratory Ontology Application")
    parser.add_argument("--cli", action="store_true", help="Run CLI demonstration instead of web server")
    parser.add_argument("--host", default="127.0.0.1", help="Web server host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8080, help="Web server port (default: 8080)")
    args = parser.parse_args()

    if args.cli:
        run_cli_demo()
    else:
        run_server(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
