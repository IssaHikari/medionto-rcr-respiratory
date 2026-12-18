"""
Generates the Jupyter Notebook `notebook_rcr_ontologie.ipynb` for the RCR project.
"""

from pathlib import Path
import nbformat as nbf

ROOT_DIR = Path(__file__).resolve().parent.parent
NB_PATH = ROOT_DIR / "notebook_rcr_ontologie.ipynb"


def build_notebook() -> Path:
    nb = nbf.v4.new_notebook()
    cells = []

    cells.append(nbf.v4.new_markdown_cell(
        "# Projet RCR : Ontologie Médicale Hospitalière (inspirée de SNOMED CT)\n"
        "**Domaine d'application :** Pathologies respiratoires, symptômes, organes, médicaments et raisonnement diagnostique simple.\n\n"
        "Ce notebook démontre :\n"
        "1. Le chargement et l'inspection de l'ontologie `RespiratoryDiseases.owl` (RDFLib & Owlready2).\n"
        "2. Le raisonnement sémantique OWL (méréologie transitive `partOf`, chaîne de propriétés `affects o partOf -> affects`, classes définies `EquivalentClass`).\n"
        "3. L'exécution des requêtes SPARQL 1.1 hospitalières.\n"
        "4. L'évaluation du moteur d'aide au diagnostic sur une cohorte de 10 cas cliniques."
    ))

    cells.append(nbf.v4.new_code_cell(
        "import json\n"
        "from pathlib import Path\n"
        "import matplotlib.pyplot as plt\n"
        "from src.ontology_manager import OntologyManager\n"
        "from src.diagnostic_engine import DiagnosticEngine, PatientInput\n"
        "from src.sparql_queries import PRESET_SPARQL_QUERIES\n"
        "from scripts.evaluate_system import evaluate\n\n"
        "om = OntologyManager('RespiratoryDiseases.owl')\n"
        "engine = DiagnosticEngine(om)\n"
        "metrics = om.get_metrics()\n"
        "print(json.dumps(metrics, indent=2, ensure_ascii=False))"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## 1. Raisonnement Méréologique (`affects o partOf -> affects`) et Classes Définies OWL"
    ))

    cells.append(nbf.v4.new_code_cell(
        "for name, d in om.diseases.items():\n"
        "    print(f'[{d.snomed_code}] {d.label_fr}')\n"
        "    print(f'   Organes directs : {d.direct_organs}')\n"
        "    print(f'   Organes inférés : {d.inferred_organs}')\n"
        "    print(f'   Classes OWL     : {d.inferred_types}\\n')"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## 2. Exécution des Requêtes SPARQL Hospitalières"
    ))

    cells.append(nbf.v4.new_code_cell(
        "for q in PRESET_SPARQL_QUERIES:\n"
        "    res = om.execute_sparql(q['query'])\n"
        "    print(f\"{q['title']} -> {res['count']} résultat(s)\")\n"
        "    for row in res['rows'][:3]:\n"
        "        print('  ', row)\n"
        "    print()"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## 3. Raisonnement Clinique sur les Patients Hospitalisés (ABox)"
    ))

    cells.append(nbf.v4.new_code_cell(
        "for pat in om.patients:\n"
        "    diag = engine.diagnose(PatientInput(\n"
        "        symptoms=pat['symptoms'],\n"
        "        risk_factors=pat['risk_factors'],\n"
        "        age=pat['age'],\n"
        "        temperature=pat['temperature'],\n"
        "        spo2=pat['spo2'],\n"
        "        patient_name=pat['name'],\n"
        "    ))\n"
        "    top = diag['differential_diagnoses'][0]\n"
        "    print(f\"{pat['name']} -> Triage: {diag['triage_level']} | Top: {top['label_fr']} ({top['confidence']}%)\")\n"
        "    print('   Trace:', diag['reasoning_trace'][:2])"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## 4. Évaluation Quantitative sur 10 Cas Cliniques"
    ))

    cells.append(nbf.v4.new_code_cell(
        "summary = evaluate()\n"
        "print(f\"Top-1 Accuracy: {summary['top1_accuracy']}% | Top-3 Accuracy: {summary['top3_accuracy']}% | Triage Accuracy: {summary['triage_accuracy']}%\")\n\n"
        "names = [r['case_id'] for r in summary['details']]\n"
        "confs = [r['confidence'] for r in summary['details']]\n"
        "plt.figure(figsize=(10, 4))\n"
        "plt.bar(names, confs, color='#0f766e')\n"
        "plt.ylim(0, 105)\n"
        "plt.ylabel('Score de confiance sémantique (%)')\n"
        "plt.title('Performance du moteur diagnostique sur la cohorte test (10 cas)')\n"
        "plt.grid(axis='y', linestyle='--', alpha=0.5)\n"
        "plt.show()"
    ))

    nb["cells"] = cells
    nbf.write(nb, str(NB_PATH))
    return NB_PATH


if __name__ == "__main__":
    p = build_notebook()
    print(f"Notebook written to {p}")
