"""
Generates a cleanly formatted Word document `Rapport_Projet_RCR.docx` (approx. 10-15 pages)
with cover block, structured French academic chapters, tables, and embedded figures.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

from scripts.evaluate_system import evaluate
from src.ontology_manager import OntologyManager
from src.sparql_queries import PRESET_SPARQL_QUERIES

FIG_DIR = ROOT_DIR / "docs" / "figures"
OUT_DOCX = ROOT_DIR / "Rapport_Projet_RCR.docx"


def add_heading_styled(doc: Document, text: str, level: int = 1) -> None:
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        run.font.color.rgb = RGBColor(15, 118, 110) if level <= 2 else RGBColor(15, 23, 42)


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        for run in hdr_cells[i].paragraphs[0].runs:
            run.bold = True
            run.font.size = Pt(9.5)
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
            for run in cells[i].paragraphs[0].runs:
                run.font.size = Pt(9)
    doc.add_paragraph("")


def add_figure(doc: Document, filename: str, caption: str, width_in: float = 6.2) -> None:
    path = FIG_DIR / filename
    if not path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(path), width=Inches(width_in))
    cap = doc.add_paragraph(caption)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in cap.runs:
        r.italic = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(71, 85, 105)


def build_docx() -> Path:
    om = OntologyManager()
    metrics = om.get_metrics()
    summary = evaluate()

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.line_spacing = 1.15

    # Cover Page
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_top = p_top.add_run("PROJET DE REPRÉSENTATION DES CONNAISSANCES ET RAISONNEMENT (RCR)\n")
    r_top.bold = True
    r_top.font.size = Pt(13)
    r_top.font.color.rgb = RGBColor(15, 118, 110)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(48)
    p_title.paragraph_format.space_after = Pt(18)
    r_title = p_title.add_run(
        "Ontologie Médicale Hospitalière des Maladies Respiratoires\n"
        "(Inspirée de SNOMED CT) et Moteur de Raisonnement Diagnostique"
    )
    r_title.bold = True
    r_title.font.size = Pt(20)
    r_title.font.color.rgb = RGBColor(15, 23, 42)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.add_run(
        "Thème : Ontologie médicale pour un hôpital (inspirée de SNOMED CT) : maladies, symptômes, "
        "médicaments, organes et raisonnement de diagnostic simple.\n\n"
        "Livrables : RespiratoryDiseases.owl | Application Web & CLI MediOnto RCR | "
        "Console SPARQL 1.1 | Notebook Jupyter | Jeu de données cliniques\n\n"
        "Date limite de remise : 24 Décembre 2026"
    ).font.size = Pt(11)

    doc.add_page_break()

    # Résumé
    add_heading_styled(doc, "Résumé exécutif", level=1)
    doc.add_paragraph(
        f"Ce rapport détaille la conception, l'implémentation et l'évaluation d'une ontologie médicale hospitalière "
        f"en OWL 2 DL dédiée aux pathologies respiratoires (RespiratoryDiseases.owl), inspirée de la terminologie "
        f"clinique internationale SNOMED CT, ainsi que du prototype applicatif MediOnto RCR. "
        f"À partir de l'ébauche initiale centrée sur la rhinopharyngite aiguë (26 classes et 4 propriétés), "
        f"l'ontologie a été enrichie pour atteindre {metrics['total_classes']} classes OWL, "
        f"{metrics['total_object_properties']} propriétés objet, {metrics['total_data_properties']} propriétés de données, "
        f"{metrics['total_annotation_properties']} propriétés d'annotation (snomedCode, icd10Code, clinicalGuideline), "
        f"{metrics['total_individuals']} individus (ABox) et {metrics['total_triples']} triplets RDF, dont "
        f"{metrics['snomed_mapped_concepts']} concepts alignés sur des identifiants SNOMED CT."
    )
    doc.add_paragraph(
        f"Le moteur de raisonnement sémantique combine la subsomption hiérarchique OWL, la méréologie anatomique "
        f"transitive (partOf), la chaîne de propriétés (affects o partOf -> affects), la classification par classes "
        f"définies (EquivalentClass) et la détection des contre-indications médicamenteuses. Sur une cohorte de test "
        f"de {summary['total_cases']} cas cliniques hospitaliers, le système atteint {summary['top1_accuracy']}% de "
        f"précision diagnostique Top-1, {summary['triage_accuracy']}% de précision de triage et "
        f"{summary['safety_checks_passed']}/{summary['safety_checks_total']} alertes de sécurité thérapeutique."
    )

    # Chapitre 1
    add_heading_styled(doc, "1. Présentation du thème et du domaine d'application", level=1)
    add_heading_styled(doc, "1.1 Contexte hospitalier et enjeux de la RCR", level=2)
    doc.add_paragraph(
        "En milieu hospitalier, l'évaluation d'un patient présentant une symptomatologie respiratoire exige de relier "
        "rapidement des observations hétérogènes : symptômes cliniques (toux sèche ou productive, dyspnée, douleur "
        "thoracique, fièvre, anosmie), constantes vitales (température, saturation en oxygène SpO2), facteurs de "
        "risque (tabagisme, âge, immunodépression, allergies médicamenteuses), localisation anatomique et agents "
        "pathogènes suspectés. Les systèmes relationnels traditionnels peinent à exploiter la sémantique médicale "
        "implicite sans multiplication de jointures complexes et de règles codées en dur."
    )
    doc.add_paragraph(
        "La Représentation des Connaissances et le Raisonnement (RCR) apportent une réponse formelle grâce aux "
        "standards du Web Sémantique (RDF/RDFS, OWL 2 DL, SPARQL 1.1). Les connaissances médicales deviennent "
        "déclaratives, interopérables, vérifiables logiquement par un raisonneur et directement exploitables pour "
        "produire des inférences explicables devant le clinicien."
    )

    add_heading_styled(doc, "1.2 Inspiration de la terminologie SNOMED CT", level=2)
    doc.add_paragraph(
        "SNOMED CT (Systematized Nomenclature of Medicine — Clinical Terms) est la terminologie médicale de référence "
        "mondiale. Notre modélisation adopte trois principes fondateurs de SNOMED CT :"
    )
    for bullet in [
        "Séparation en axes conceptuels orthogonaux et disjoints : Maladies (Disorder), Symptômes (Finding), "
        "Organes (Body Structure), Médicaments (Pharmaceutical Product), Pathogènes (Organism), Facteurs de risque et Patients.",
        "Alignement terminologique explicite : chaque concept clé porte les propriétés d'annotation :snomedCode "
        "(ex. 82272006 pour la rhinopharyngite aiguë, 385093006 pour la pneumonie communautaire, 195967001 pour "
        "l'asthme bronchique, 372687004 pour l'amoxicilline) et :icd10Code pour les pathologies.",
        "Raisonnement anatomique structure-tout-partie (SEP / méréologie) : modélisation de la relation transitive "
        ":partOf permettant de propager automatiquement l'atteinte d'un sous-organe vers son système contenant.",
    ]:
        doc.add_paragraph(bullet, style="List Bullet")

    add_heading_styled(doc, "1.3 Délimitation du domaine : pathologies respiratoires", level=2)
    doc.add_paragraph(
        "En respectant l'amorce initiée dans RespiratoryDiseases.owl (rhinopharyngite aiguë, 4 virus, 8 symptômes, "
        "3 structures nasales et 4 facteurs de risque), le domaine a été consolidé autour de 10 pathologies "
        "respiratoires représentatives des consultations hospitalières et des urgences :"
    )
    add_table(
        doc,
        ["Catégorie clinique", "Pathologies modélisées", "Code SNOMED CT / CIM-10"],
        [
            ["Voies respiratoires supérieures", "Rhinopharyngite aiguë, Sinusite aiguë, Pharyngite / Angine aiguë", "82272006 (J00), 195653007 (J01), 27321001 (J02)"],
            ["Voies respiratoires inférieures", "Bronchite aiguë, Pneumonie communautaire, Grippe saisonnière, COVID-19", "10509002 (J20), 385093006 (J18), 6142004 (J10), 1119302008 (U07.1)"],
            ["Pathologies chroniques", "Asthme bronchique, BPCO, Rhinite allergique", "195967001 (J45), 13645005 (J44), 61582000 (J30)"],
        ],
    )

    doc.add_page_break()

    # Chapitre 2
    add_heading_styled(doc, "2. Démarche de modélisation et choix techniques", level=1)
    add_heading_styled(doc, "2.1 Questions de compétence (Competency Questions)", level=2)
    doc.add_paragraph(
        "Conformément à la méthodologie Methontology / Ontology 101, la conception a été guidée par cinq questions "
        "de compétence cliniques :"
    )
    for cq in [
        "CQ1 : Quelles pathologies correspondent à un profil de symptômes et de facteurs de risque donné ?",
        "CQ2 : Si une pneumonie affecte les Alvéoles pulmonaires, le système infère-t-il l'atteinte des Poumons et des Voies respiratoires inférieures ?",
        "CQ3 : Quelles pathologies sont d'origine virale vs bactérienne afin de prévenir l'antibiothérapie inutile ?",
        "CQ4 : Quels patients doivent être classés en priorité d'urgence respiratoire (UrgentTriagePatient) ?",
        "CQ5 : Quels médicaments doivent être écartés automatiquement en présence d'allergies ou d'antécédents ?",
    ]:
        doc.add_paragraph(cq, style="List Bullet")

    add_heading_styled(doc, "2.2 Structure TBox, propriétés et axiomes OWL 2 DL", level=2)
    doc.add_paragraph(
        "Les 7 super-classes de haut niveau sont déclarées mutuellement disjointes via owl:AllDisjoint. "
        "De même, les sous-classes d'agents pathogènes (:Virus et :Bacteria) sont disjointes. "
        "Chaque pathologie est définie par des restrictions existentielles (owl:someValuesFrom) sur les propriétés "
        ":hasSymptom, :affects, :causedBy, :hasRiskFactor et :treatedBy."
    )
    add_table(
        doc,
        ["Type d'élément OWL", "Détail des propriétés / axiomes implémentés"],
        [
            ["Propriétés inverses", "hasSymptom <-> isSymptomOf ; affects <-> affectedBy ; causedBy <-> causes ; treatedBy <-> treats ; partOf <-> hasPart"],
            ["Propriétés transitives", "partOf et hasPart sur AnatomicalStructure (fermeture hiérarchique des organes)"],
            ["Chaîne de propriétés OWL 2", "affects o partOf -> affects (propagation automatique des lésions vers les organes parents)"],
            ["Classes définies (EquivalentClass)", "UpperRespiratoryTractDisease, LowerRespiratoryTractDisease, InfectiousDisease, ViralRespiratoryDisease, BacterialRespiratoryDisease, SevereRespiratoryDisease, UrgentTriagePatient, SuspectedBacterialPatient, SuspectedViralUpperPatient, SuspectedAsthmaPatient"],
            ["Propriétés patient & thérapeutiques", "presentsSymptom, hasRiskProfile, diagnosedWith, prescribedMedication, treatsSymptom, contraindicatedFor"],
            ["Propriétés de données (owl:hasValue & ABox)", "patientName, patientAge, bodyTemperature, oxygenSaturation, severityLevel, isContagious, requiresPrescription, typicalDurationDays"],
            ["Propriétés d'annotation", "snomedCode (78 concepts), icd10Code (10 pathologies), clinicalGuideline (10 recommandations)"],
        ],
    )

    add_heading_styled(doc, "2.3 Justification des choix techniques", level=2)
    doc.add_paragraph(
        "1. Format RDF/XML standard : Le fichier initial généré par Protégé utilisait la syntaxe OWL/XML avec un préfixe "
        "résiduel (untitled-ontology-3). Nous avons normalisé l'ontologie au format RDF/XML avec un xml:base unifié, "
        "garantissant une ouverture sans erreur dans Protégé (HermiT/Pellet) et une ingestion directe par RDFLib et Owlready2."
    )
    doc.add_paragraph(
        "2. Moteur d'inférence hybride Python (Owlready2 + RDFLib) : L'exécution d'un raisonneur Java externe en continu "
        "dans une application Web introduit une latence de démarrage importante. Notre module OntologyManager calcule en Python "
        "pur la fermeture transitive partOf+, l'inférence affects o partOf, la classification EquivalentClass et expose "
        "un moteur SPARQL 1.1 natif."
    )
    doc.add_paragraph(
        "3. Architecture Web autonome hors ligne : Le serveur Python (ThreadingHTTPServer) sert une interface HTML5/CSS/Canvas "
        "sans dépendance CDN externe, permettant la démonstration devant le jury en toute circonstance (mode Web ou mode CLI)."
    )

    doc.add_page_break()

    # Chapitre 3
    add_heading_styled(doc, "3. Présentation des résultats et évaluation", level=1)
    add_heading_styled(doc, "3.1 Métriques de l'ontologie et requêtes SPARQL", level=2)
    doc.add_paragraph(
        f"L'ontologie finale totalise {metrics['total_triples']} triplets RDF, {metrics['total_classes']} classes OWL "
        f"et {metrics['total_individuals']} individus (ABox). "
        f"La figure 1 illustre la répartition des concepts par axe SNOMED CT et le nombre de résultats retournés par "
        f"chacune des {len(PRESET_SPARQL_QUERIES)} requêtes SPARQL hospitalières implémentées."
    )
    add_figure(
        doc,
        "fig1_ontology_metrics_sparql.png",
        f"Figure 1 : Répartition des {metrics['total_classes']} classes OWL et résultats des {len(PRESET_SPARQL_QUERIES)} requêtes SPARQL.",
    )

    sparql_rows = []
    for i, q in enumerate(PRESET_SPARQL_QUERIES, 1):
        cnt = om.execute_sparql(q["query"])["count"]
        sparql_rows.append([f"Q{i}", q["title"].split(". ", 1)[-1], str(cnt)])
    add_table(doc, ["ID", "Objectif de la requête SPARQL 1.1", "Lignes retournées"], sparql_rows)

    add_heading_styled(doc, "3.2 Graphe sémantique et raisonnement méréologique", level=2)
    doc.add_paragraph(
        "La figure 2 présente le sous-graphe sémantique autour de la pneumonie communautaire et de l'asthme bronchique, "
        "montrant l'interconnexion des maladies, symptômes, organes, médicaments, pathogènes et facteurs de risque."
    )
    add_figure(doc, "fig2_knowledge_graph_subgraph.png", "Figure 2 : Sous-graphe sémantique OWL (Pneumonie communautaire & Asthme bronchique).")

    doc.add_paragraph(
        "La figure 3 illustre la hiérarchie anatomique partOf et la propagation affects o partOf -> affects : "
        "l'atteinte des alvéoles par la pneumonie infère automatiquement l'atteinte des poumons et des voies respiratoires inférieures."
    )
    add_figure(doc, "fig3_mereology_partof.png", "Figure 3 : Méréologie transitive partOf et propagation affects o partOf -> affects.")

    add_heading_styled(doc, "3.3 Évaluation clinique sur la cohorte hospitalière", level=2)
    doc.add_paragraph(
        "Le moteur diagnostique a été évalué sur les 10 cas cliniques du jeu de données data/patients_hospital.json "
        "couvrant l'ensemble des 10 pathologies modélisées. Chaque cas intègre des symptômes, des constantes vitales "
        "et d'éventuelles contre-indications médicamenteuses."
    )
    eval_rows = []
    for r in summary["details"]:
        eval_rows.append([
            r["case_id"],
            r["patient"],
            r["expected"],
            r["predicted_top1"],
            f"{r['confidence']}%",
            r["triage"],
            ", ".join(r["blocked"]) if r["blocked"] else "-",
        ])
    add_table(
        doc,
        ["Cas", "Patient", "Attendu", "Prédit (Top-1)", "Score", "Triage", "Méd. écarté"],
        eval_rows,
    )
    add_figure(doc, "fig4_diagnostic_evaluation.png", "Figure 4 : Scores de confiance sémantique et niveaux de triage sur la cohorte test (10 cas).")

    doc.add_page_break()

    # Chapitre 4
    add_heading_styled(doc, "4. Analyse critique : limites et perspectives", level=1)
    add_heading_styled(doc, "4.1 Limites identifiées", level=2)
    for title, desc in [
        ("Hypothèse du monde ouvert (OWA) vs monde fermé :",
         "En OWL 2 DL, l'absence d'un symptôme dans les faits d'un patient ne prouve pas son absence biologique. "
         "Le diagnostic différentiel nécessite donc une couche algorithmique en monde fermé pour pénaliser les symptômes manquants."),
        ("Absence d'incertitude probabiliste native :",
         "Les axiomes OWL sont déterministes (vrai/faux). Ils ne traduisent pas la fréquence clinique d'un symptôme "
         "(ex. anosmie très spécifique du COVID-19). La pondération a dû être externalisée dans le moteur Python."),
        ("Périmètre clinique limité aux signes cliniques :",
         "L'ontologie couvre 10 pathologies respiratoires sans intégrer encore l'imagerie (radiographie thoracique) "
         "ni la biologie (CRP, hémocultures, PCR)."),
        ("Passage à l'échelle en mémoire vive :",
         "Le chargement complet du graphe RDF en RAM via RDFLib convient à un prototype hospitalier (< 5 000 triplets) "
         "mais nécessiterait un triplestore distribué en production."),
    ]:
        p = doc.add_paragraph(style="List Bullet")
        r1 = p.add_run(title + " ")
        r1.bold = True
        p.add_run(desc)

    add_heading_styled(doc, "4.2 Perspectives d'amélioration", level=2)
    for title, desc in [
        ("Ontologie probabiliste / Réseaux Bayésiens :",
         "Coupler OWL 2 DL avec un formalisme probabiliste (PR-OWL ou réseau bayésien) calibré sur des cohortes réelles."),
        ("Règles SWRL et scores cliniques validés :",
         "Intégrer des règles SWRL pour automatiser des scores hospitaliers reconnus (CURB-65, score de Centor)."),
        ("Triplestore et interopérabilité HL7 FHIR :",
         "Déployer l'ontologie sur Ontotext GraphDB ou Apache Jena Fuseki et connecter le module patient aux ressources HL7 FHIR."),
        ("Validation par un comité médical :",
         "Faire auditer la base de connaissances et les contre-indications par des pneumologues sur dossiers anonymisés."),
    ]:
        p = doc.add_paragraph(style="List Bullet")
        r1 = p.add_run(title + " ")
        r1.bold = True
        p.add_run(desc)

    add_heading_styled(doc, "Conclusion", level=1)
    doc.add_paragraph(
        "Ce projet concrétise l'apport des ontologies OWL 2 DL inspirées de SNOMED CT pour l'aide à la décision médicale "
        "hospitalière. L'ensemble livré (RespiratoryDiseases.owl, moteur de raisonnement Python, application Web hors ligne, "
        "console SPARQL, notebook Jupyter et benchmark de 10 cas) forme un prototype fonctionnel complet, rigoureux et "
        "directement réutilisable en soutenance."
    )

    doc.save(str(OUT_DOCX))
    return OUT_DOCX


if __name__ == "__main__":
    p = build_docx()
    print(f"Generated Word report: {p}")
