"""
Curated Hospital SPARQL Queries for RespiratoryDiseases.owl.
"""

from typing import Dict, List

PREFIXES = """PREFIX : <http://www.semanticweb.org/medical/ontologies/2026/respiratory-diseases#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""

PRESET_SPARQL_QUERIES: List[Dict[str, str]] = [
    {
        "id": "q1_diseases_snomed",
        "title": "1. Catalogue des maladies respiratoires & codes SNOMED CT / CIM-10",
        "description": "Liste toutes les pathologies modélisées avec leur libellé français, code SNOMED CT et code CIM-10.",
        "query": PREFIXES + """SELECT ?maladie ?labelFR ?snomed ?cim10 WHERE {
  ?maladie rdfs:subClassOf+ :RespiratoryDisease .
  OPTIONAL { ?maladie rdfs:label ?labelFR . FILTER(LANG(?labelFR) = "fr") }
  OPTIONAL { ?maladie :snomedCode ?snomed . }
  OPTIONAL { ?maladie :icd10Code ?cim10 . }
}
ORDER BY ?labelFR""",
    },
    {
        "id": "q2_disease_symptoms",
        "title": "2. Profil clinique : Maladies et leurs symptômes (axiomes OWL)",
        "description": "Extrait les restrictions existentielles `hasSymptom some ...` définissant chaque maladie.",
        "query": PREFIXES + """SELECT ?maladieLabel ?symptomeLabel ?snomedSym WHERE {
  ?maladie rdfs:subClassOf ?r .
  ?r a owl:Restriction ;
     owl:onProperty :hasSymptom ;
     owl:someValuesFrom ?symptome .
  ?maladie rdfs:label ?maladieLabel . FILTER(LANG(?maladieLabel) = "fr")
  ?symptome rdfs:label ?symptomeLabel . FILTER(LANG(?symptomeLabel) = "fr")
  OPTIONAL { ?symptome :snomedCode ?snomedSym . }
}
ORDER BY ?maladieLabel ?symptomeLabel""",
    },
    {
        "id": "q3_bacterial_vs_viral",
        "title": "3. Pathologies infectieuses et agents pathogènes (Virus vs Bactéries)",
        "description": "Identifie l'étiologie infectieuse pour guider la prescription raisonnée d'antibiotiques.",
        "query": PREFIXES + """SELECT ?maladieLabel ?pathogeneLabel ?typePathogene WHERE {
  ?maladie rdfs:subClassOf ?r .
  ?r a owl:Restriction ;
     owl:onProperty :causedBy ;
     owl:someValuesFrom ?pathogene .
  ?pathogene rdfs:subClassOf ?typePathogene .
  FILTER(?typePathogene IN (:Virus, :Bacteria))
  ?maladie rdfs:label ?maladieLabel . FILTER(LANG(?maladieLabel) = "fr")
  ?pathogene rdfs:label ?pathogeneLabel . FILTER(LANG(?pathogeneLabel) = "fr")
}
ORDER BY ?typePathogene ?maladieLabel""",
    },
    {
        "id": "q4_medications_contraindications",
        "title": "4. Médicaments, maladies cibles et contre-indications",
        "description": "Croise les traitements recommandés (`treatedBy`) avec les contre-indications (`contraindicatedFor`).",
        "query": PREFIXES + """SELECT ?maladieLabel ?medLabel ?snomedMed ?contraLabel WHERE {
  ?maladie rdfs:subClassOf ?r .
  ?r a owl:Restriction ;
     owl:onProperty :treatedBy ;
     owl:someValuesFrom ?med .
  ?maladie rdfs:label ?maladieLabel . FILTER(LANG(?maladieLabel) = "fr")
  ?med rdfs:label ?medLabel . FILTER(LANG(?medLabel) = "fr")
  OPTIONAL { ?med :snomedCode ?snomedMed . }
  OPTIONAL {
    ?med rdfs:subClassOf ?rc .
    ?rc a owl:Restriction ;
        owl:onProperty :contraindicatedFor ;
        owl:someValuesFrom ?contra .
    ?contra rdfs:label ?contraLabel . FILTER(LANG(?contraLabel) = "fr")
  }
}
ORDER BY ?maladieLabel ?medLabel""",
    },
    {
        "id": "q5_mereology_partof",
        "title": "5. Méréologie anatomique transitive (partOf+)",
        "description": "Utilise les Property Paths SPARQL 1.1 (:partOf+) pour explorer la hiérarchie des organes.",
        "query": PREFIXES + """SELECT ?organeLabel ?conteneurLabel WHERE {
  ?organe :partOf+ ?conteneur .
  ?organe rdfs:label ?organeLabel . FILTER(LANG(?organeLabel) = "fr")
  ?conteneur rdfs:label ?conteneurLabel . FILTER(LANG(?conteneurLabel) = "fr")
}
ORDER BY ?organeLabel ?conteneurLabel""",
    },
    {
        "id": "q6_hospital_patients",
        "title": "6. Dossiers des patients hospitalisés et signes vitaux",
        "description": "Interroge les instances de la classe Patient (ABox) avec âge, température, SpO2 et symptômes.",
        "query": PREFIXES + """SELECT ?patient ?nom ?age ?temp ?spo2 (GROUP_CONCAT(DISTINCT ?symName; SEPARATOR=", ") AS ?symptomes) WHERE {
  ?patient a :Patient ;
           :patientName ?nom ;
           :patientAge ?age ;
           :bodyTemperature ?temp ;
           :oxygenSaturation ?spo2 ;
           :presentsSymptom ?symInst .
  ?symInst a ?symCls .
  ?symCls rdfs:label ?symName . FILTER(LANG(?symName) = "fr")
}
GROUP BY ?patient ?nom ?age ?temp ?spo2
ORDER BY ?spo2""",
    },
    {
        "id": "q7_urgent_patients_sparql",
        "title": "7. Détection SPARQL des patients à risque critique (SpO2 <= 94% ou T >= 38.5°C)",
        "description": "Identifie automatiquement les patients nécessitant une prise en charge prioritaire.",
        "query": PREFIXES + """SELECT ?nom ?age ?temp ?spo2 WHERE {
  ?p a :Patient ;
     :patientName ?nom ;
     :patientAge ?age ;
     :bodyTemperature ?temp ;
     :oxygenSaturation ?spo2 .
  FILTER(?spo2 <= 94 || ?temp >= 38.5)
}
ORDER BY ?spo2 DESC(?temp)""",
    },
    {
        "id": "q8_symptom_lookup_dyspnea",
        "title": "8. Diagnostic différentiel rapide : Maladies causant une dyspnée",
        "description": "Trouve toutes les pathologies respiratoires associées au symptôme `Dyspnea`.",
        "query": PREFIXES + """SELECT ?maladieLabel ?snomed ?organeLabel WHERE {
  ?maladie rdfs:subClassOf ?r1 ;
           rdfs:subClassOf ?r2 .
  ?r1 a owl:Restriction ; owl:onProperty :hasSymptom ; owl:someValuesFrom :Dyspnea .
  ?r2 a owl:Restriction ; owl:onProperty :affects ; owl:someValuesFrom ?organe .
  ?maladie rdfs:label ?maladieLabel . FILTER(LANG(?maladieLabel) = "fr")
  ?organe rdfs:label ?organeLabel . FILTER(LANG(?organeLabel) = "fr")
  OPTIONAL { ?maladie :snomedCode ?snomed . }
}
ORDER BY ?maladieLabel""",
    },
]
