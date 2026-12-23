"""
Curated Hospital SPARQL Queries for RespiratoryDiseases.owl (EN & FR).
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
        "title": "1. Catalog of respiratory diseases & SNOMED CT / ICD-10 codes",
        "title_en": "1. Catalog of respiratory diseases & SNOMED CT / ICD-10 codes",
        "title_fr": "1. Catalogue des maladies respiratoires & codes SNOMED CT / CIM-10",
        "description": "Lists all modeled diseases with their English label, SNOMED CT code, and ICD-10 code.",
        "description_en": "Lists all modeled diseases with their English label, SNOMED CT code, and ICD-10 code.",
        "description_fr": "Liste toutes les pathologies modélisées avec leur libellé français, code SNOMED CT et code CIM-10.",
        "query": PREFIXES + """SELECT ?disease ?labelEN ?snomed ?icd10 WHERE {
  ?disease rdfs:subClassOf+ :RespiratoryDisease .
  OPTIONAL { ?disease rdfs:label ?labelEN . FILTER(LANG(?labelEN) = "en") }
  OPTIONAL { ?disease :snomedCode ?snomed . }
  OPTIONAL { ?disease :icd10Code ?icd10 . }
}
ORDER BY ?labelEN""",
        "query_en": PREFIXES + """SELECT ?disease ?labelEN ?snomed ?icd10 WHERE {
  ?disease rdfs:subClassOf+ :RespiratoryDisease .
  OPTIONAL { ?disease rdfs:label ?labelEN . FILTER(LANG(?labelEN) = "en") }
  OPTIONAL { ?disease :snomedCode ?snomed . }
  OPTIONAL { ?disease :icd10Code ?icd10 . }
}
ORDER BY ?labelEN""",
        "query_fr": PREFIXES + """SELECT ?maladie ?labelFR ?snomed ?cim10 WHERE {
  ?maladie rdfs:subClassOf+ :RespiratoryDisease .
  OPTIONAL { ?maladie rdfs:label ?labelFR . FILTER(LANG(?labelFR) = "fr") }
  OPTIONAL { ?maladie :snomedCode ?snomed . }
  OPTIONAL { ?maladie :icd10Code ?cim10 . }
}
ORDER BY ?labelFR""",
    },
    {
        "id": "q2_disease_symptoms",
        "title": "2. Clinical profile: Diseases and their symptoms (OWL axioms)",
        "title_en": "2. Clinical profile: Diseases and their symptoms (OWL axioms)",
        "title_fr": "2. Profil clinique : Maladies et leurs symptômes (axiomes OWL)",
        "description": "Extracts the existential restrictions `hasSymptom some ...` defining each disease.",
        "description_en": "Extracts the existential restrictions `hasSymptom some ...` defining each disease.",
        "description_fr": "Extrait les restrictions existentielles `hasSymptom some ...` définissant chaque maladie.",
        "query": PREFIXES + """SELECT ?diseaseLabel ?symptomLabel ?snomedSym WHERE {
  ?disease rdfs:subClassOf ?r .
  ?r a owl:Restriction ;
     owl:onProperty :hasSymptom ;
     owl:someValuesFrom ?symptom .
  ?disease rdfs:label ?diseaseLabel . FILTER(LANG(?diseaseLabel) = "en")
  ?symptom rdfs:label ?symptomLabel . FILTER(LANG(?symptomLabel) = "en")
  OPTIONAL { ?symptom :snomedCode ?snomedSym . }
}
ORDER BY ?diseaseLabel ?symptomLabel""",
        "query_en": PREFIXES + """SELECT ?diseaseLabel ?symptomLabel ?snomedSym WHERE {
  ?disease rdfs:subClassOf ?r .
  ?r a owl:Restriction ;
     owl:onProperty :hasSymptom ;
     owl:someValuesFrom ?symptom .
  ?disease rdfs:label ?diseaseLabel . FILTER(LANG(?diseaseLabel) = "en")
  ?symptom rdfs:label ?symptomLabel . FILTER(LANG(?symptomLabel) = "en")
  OPTIONAL { ?symptom :snomedCode ?snomedSym . }
}
ORDER BY ?diseaseLabel ?symptomLabel""",
        "query_fr": PREFIXES + """SELECT ?maladieLabel ?symptomeLabel ?snomedSym WHERE {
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
        "title": "3. Infectious diseases and pathogens (Viruses vs Bacteria)",
        "title_en": "3. Infectious diseases and pathogens (Viruses vs Bacteria)",
        "title_fr": "3. Pathologies infectieuses et agents pathogènes (Virus vs Bactéries)",
        "description": "Identifies the infectious etiology to guide appropriate antibiotic prescribing.",
        "description_en": "Identifies the infectious etiology to guide appropriate antibiotic prescribing.",
        "description_fr": "Identifie l'étiologie infectieuse pour guider la prescription raisonnée d'antibiotiques.",
        "query": PREFIXES + """SELECT ?diseaseLabel ?pathogenLabel ?pathogenType WHERE {
  ?disease rdfs:subClassOf ?r .
  ?r a owl:Restriction ;
     owl:onProperty :causedBy ;
     owl:someValuesFrom ?pathogen .
  ?pathogen rdfs:subClassOf ?pathogenType .
  FILTER(?pathogenType IN (:Virus, :Bacteria))
  ?disease rdfs:label ?diseaseLabel . FILTER(LANG(?diseaseLabel) = "en")
  ?pathogen rdfs:label ?pathogenLabel . FILTER(LANG(?pathogenLabel) = "en")
}
ORDER BY ?pathogenType ?diseaseLabel""",
        "query_en": PREFIXES + """SELECT ?diseaseLabel ?pathogenLabel ?pathogenType WHERE {
  ?disease rdfs:subClassOf ?r .
  ?r a owl:Restriction ;
     owl:onProperty :causedBy ;
     owl:someValuesFrom ?pathogen .
  ?pathogen rdfs:subClassOf ?pathogenType .
  FILTER(?pathogenType IN (:Virus, :Bacteria))
  ?disease rdfs:label ?diseaseLabel . FILTER(LANG(?diseaseLabel) = "en")
  ?pathogen rdfs:label ?pathogenLabel . FILTER(LANG(?pathogenLabel) = "en")
}
ORDER BY ?pathogenType ?diseaseLabel""",
        "query_fr": PREFIXES + """SELECT ?maladieLabel ?pathogeneLabel ?typePathogene WHERE {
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
        "title": "4. Medications, target diseases, and contraindications",
        "title_en": "4. Medications, target diseases, and contraindications",
        "title_fr": "4. Médicaments, maladies cibles et contre-indications",
        "description": "Cross-references recommended treatments (`treatedBy`) with contraindications (`contraindicatedFor`).",
        "description_en": "Cross-references recommended treatments (`treatedBy`) with contraindications (`contraindicatedFor`).",
        "description_fr": "Croise les traitements recommandés (`treatedBy`) avec les contre-indications (`contraindicatedFor`).",
        "query": PREFIXES + """SELECT ?diseaseLabel ?medLabel ?snomedMed ?contraLabel WHERE {
  ?disease rdfs:subClassOf ?r .
  ?r a owl:Restriction ;
     owl:onProperty :treatedBy ;
     owl:someValuesFrom ?med .
  ?disease rdfs:label ?diseaseLabel . FILTER(LANG(?diseaseLabel) = "en")
  ?med rdfs:label ?medLabel . FILTER(LANG(?medLabel) = "en")
  OPTIONAL { ?med :snomedCode ?snomedMed . }
  OPTIONAL {
    ?med rdfs:subClassOf ?rc .
    ?rc a owl:Restriction ;
        owl:onProperty :contraindicatedFor ;
        owl:someValuesFrom ?contra .
    ?contra rdfs:label ?contraLabel . FILTER(LANG(?contraLabel) = "en")
  }
}
ORDER BY ?diseaseLabel ?medLabel""",
        "query_en": PREFIXES + """SELECT ?diseaseLabel ?medLabel ?snomedMed ?contraLabel WHERE {
  ?disease rdfs:subClassOf ?r .
  ?r a owl:Restriction ;
     owl:onProperty :treatedBy ;
     owl:someValuesFrom ?med .
  ?disease rdfs:label ?diseaseLabel . FILTER(LANG(?diseaseLabel) = "en")
  ?med rdfs:label ?medLabel . FILTER(LANG(?medLabel) = "en")
  OPTIONAL { ?med :snomedCode ?snomedMed . }
  OPTIONAL {
    ?med rdfs:subClassOf ?rc .
    ?rc a owl:Restriction ;
        owl:onProperty :contraindicatedFor ;
        owl:someValuesFrom ?contra .
    ?contra rdfs:label ?contraLabel . FILTER(LANG(?contraLabel) = "en")
  }
}
ORDER BY ?diseaseLabel ?medLabel""",
        "query_fr": PREFIXES + """SELECT ?maladieLabel ?medLabel ?snomedMed ?contraLabel WHERE {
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
        "title": "5. Transitive anatomical mereology (partOf+)",
        "title_en": "5. Transitive anatomical mereology (partOf+)",
        "title_fr": "5. Méréologie anatomique transitive (partOf+)",
        "description": "Uses SPARQL 1.1 Property Paths (:partOf+) to traverse the organ hierarchy.",
        "description_en": "Uses SPARQL 1.1 Property Paths (:partOf+) to traverse the organ hierarchy.",
        "description_fr": "Utilise les Property Paths SPARQL 1.1 (:partOf+) pour explorer la hiérarchie des organes.",
        "query": PREFIXES + """SELECT ?organLabel ?containerLabel WHERE {
  ?organ :partOf+ ?container .
  ?organ rdfs:label ?organLabel . FILTER(LANG(?organLabel) = "en")
  ?container rdfs:label ?containerLabel . FILTER(LANG(?containerLabel) = "en")
}
ORDER BY ?organLabel ?containerLabel""",
        "query_en": PREFIXES + """SELECT ?organLabel ?containerLabel WHERE {
  ?organ :partOf+ ?container .
  ?organ rdfs:label ?organLabel . FILTER(LANG(?organLabel) = "en")
  ?container rdfs:label ?containerLabel . FILTER(LANG(?containerLabel) = "en")
}
ORDER BY ?organLabel ?containerLabel""",
        "query_fr": PREFIXES + """SELECT ?organeLabel ?conteneurLabel WHERE {
  ?organe :partOf+ ?conteneur .
  ?organe rdfs:label ?organeLabel . FILTER(LANG(?organeLabel) = "fr")
  ?conteneur rdfs:label ?conteneurLabel . FILTER(LANG(?conteneurLabel) = "fr")
}
ORDER BY ?organeLabel ?conteneurLabel""",
    },
    {
        "id": "q6_hospital_patients",
        "title": "6. Hospitalized patient records",
        "title_en": "6. Hospitalized patient records",
        "title_fr": "6. Dossiers des patients hospitalisés",
        "description": "Queries instances of the Patient class (ABox) with name, age, and symptoms.",
        "description_en": "Queries instances of the Patient class (ABox) with name, age, and symptoms.",
        "description_fr": "Interroge les instances de la classe Patient (ABox) avec nom, âge et symptômes.",
        "query": PREFIXES + """SELECT ?patient ?name ?age (GROUP_CONCAT(DISTINCT ?symName; SEPARATOR=", ") AS ?symptoms) WHERE {
  ?patient a :Patient ;
           :patientName ?name ;
           :patientAge ?age ;
           :presentsSymptom ?symInst .
  ?symInst a ?symCls .
  ?symCls rdfs:label ?symName . FILTER(LANG(?symName) = "en")
}
GROUP BY ?patient ?name ?age
ORDER BY ?name""",
        "query_en": PREFIXES + """SELECT ?patient ?name ?age (GROUP_CONCAT(DISTINCT ?symName; SEPARATOR=", ") AS ?symptoms) WHERE {
  ?patient a :Patient ;
           :patientName ?name ;
           :patientAge ?age ;
           :presentsSymptom ?symInst .
  ?symInst a ?symCls .
  ?symCls rdfs:label ?symName . FILTER(LANG(?symName) = "en")
}
GROUP BY ?patient ?name ?age
ORDER BY ?name""",
        "query_fr": PREFIXES + """SELECT ?patient ?nom ?age (GROUP_CONCAT(DISTINCT ?symName; SEPARATOR=", ") AS ?symptomes) WHERE {
  ?patient a :Patient ;
           :patientName ?nom ;
           :patientAge ?age ;
           :presentsSymptom ?symInst .
  ?symInst a ?symCls .
  ?symCls rdfs:label ?symName . FILTER(LANG(?symName) = "fr")
}
GROUP BY ?patient ?nom ?age
ORDER BY ?nom""",
    },
    {
        "id": "q7_symptom_lookup_dyspnea",
        "title": "7. Quick differential diagnosis: Diseases causing dyspnea",
        "title_en": "7. Quick differential diagnosis: Diseases causing dyspnea",
        "title_fr": "7. Diagnostic différentiel rapide : Maladies causant une dyspnée",
        "description": "Finds all respiratory diseases associated with the `Dyspnea` symptom.",
        "description_en": "Finds all respiratory diseases associated with the `Dyspnea` symptom.",
        "description_fr": "Trouve toutes les pathologies respiratoires associées au symptôme `Dyspnea`.",
        "query": PREFIXES + """SELECT ?diseaseLabel ?snomed ?organLabel WHERE {
  ?disease rdfs:subClassOf ?r1 ;
           rdfs:subClassOf ?r2 .
  ?r1 a owl:Restriction ; owl:onProperty :hasSymptom ; owl:someValuesFrom :Dyspnea .
  ?r2 a owl:Restriction ; owl:onProperty :affects ; owl:someValuesFrom ?organ .
  ?disease rdfs:label ?diseaseLabel . FILTER(LANG(?diseaseLabel) = "en")
  ?organ rdfs:label ?organLabel . FILTER(LANG(?organLabel) = "en")
  OPTIONAL { ?disease :snomedCode ?snomed . }
}
ORDER BY ?diseaseLabel""",
        "query_en": PREFIXES + """SELECT ?diseaseLabel ?snomed ?organLabel WHERE {
  ?disease rdfs:subClassOf ?r1 ;
           rdfs:subClassOf ?r2 .
  ?r1 a owl:Restriction ; owl:onProperty :hasSymptom ; owl:someValuesFrom :Dyspnea .
  ?r2 a owl:Restriction ; owl:onProperty :affects ; owl:someValuesFrom ?organ .
  ?disease rdfs:label ?diseaseLabel . FILTER(LANG(?diseaseLabel) = "en")
  ?organ rdfs:label ?organLabel . FILTER(LANG(?organLabel) = "en")
  OPTIONAL { ?disease :snomedCode ?snomed . }
}
ORDER BY ?diseaseLabel""",
        "query_fr": PREFIXES + """SELECT ?maladieLabel ?snomed ?organeLabel WHERE {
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
    {
        "id": "q8_disease_clinical_metadata",
        "title": "8. Clinical metadata: contagiousness, duration, and guidelines",
        "title_en": "8. Clinical metadata: contagiousness, duration, and guidelines",
        "title_fr": "8. Métadonnées cliniques : contagiosité, durée et recommandations",
        "description": "Extracts `isContagious`, `typicalDurationDays` (`owl:hasValue` restrictions), and `clinicalGuideline`.",
        "description_en": "Extracts `isContagious`, `typicalDurationDays` (`owl:hasValue` restrictions), and `clinicalGuideline`.",
        "description_fr": "Extrait `isContagious`, `typicalDurationDays` (restrictions `owl:hasValue`) et `clinicalGuideline`.",
        "query": PREFIXES + """SELECT ?diseaseLabel ?contagious ?durationDays ?guideline WHERE {
  ?disease rdfs:subClassOf ?rCont, ?rDur .
  ?rCont a owl:Restriction ; owl:onProperty :isContagious ; owl:hasValue ?contagious .
  ?rDur a owl:Restriction ; owl:onProperty :typicalDurationDays ; owl:hasValue ?durationDays .
  ?disease rdfs:label ?diseaseLabel . FILTER(LANG(?diseaseLabel) = "en")
  OPTIONAL { ?disease :clinicalGuideline ?guideline . FILTER(LANG(?guideline) = "en") }
}
ORDER BY ?diseaseLabel""",
        "query_en": PREFIXES + """SELECT ?diseaseLabel ?contagious ?durationDays ?guideline WHERE {
  ?disease rdfs:subClassOf ?rCont, ?rDur .
  ?rCont a owl:Restriction ; owl:onProperty :isContagious ; owl:hasValue ?contagious .
  ?rDur a owl:Restriction ; owl:onProperty :typicalDurationDays ; owl:hasValue ?durationDays .
  ?disease rdfs:label ?diseaseLabel . FILTER(LANG(?diseaseLabel) = "en")
  OPTIONAL { ?disease :clinicalGuideline ?guideline . FILTER(LANG(?guideline) = "en") }
}
ORDER BY ?diseaseLabel""",
        "query_fr": PREFIXES + """SELECT ?maladieLabel ?contagieuse ?dureeJours ?guideline WHERE {
  ?maladie rdfs:subClassOf ?rCont, ?rDur .
  ?rCont a owl:Restriction ; owl:onProperty :isContagious ; owl:hasValue ?contagieuse .
  ?rDur a owl:Restriction ; owl:onProperty :typicalDurationDays ; owl:hasValue ?dureeJours .
  ?maladie rdfs:label ?maladieLabel . FILTER(LANG(?maladieLabel) = "fr")
  OPTIONAL { ?maladie :clinicalGuideline ?guideline . FILTER(LANG(?guideline) = "fr") }
}
ORDER BY ?maladieLabel""",
    },
    {
        "id": "q9_medication_symptom_relief",
        "title": "9. Medications: relieved symptoms (treatsSymptom) & prescription",
        "title_en": "9. Medications: relieved symptoms (treatsSymptom) & prescription",
        "title_fr": "9. Médicaments : symptômes soulagés (treatsSymptom) & ordonnance",
        "description": "Lists medications with prescription status (`requiresPrescription`) and relieved symptoms (`treatsSymptom`).",
        "description_en": "Lists medications with prescription status (`requiresPrescription`) and relieved symptoms (`treatsSymptom`).",
        "description_fr": "Liste les médicaments avec leur statut de prescription (`requiresPrescription`) et les symptômes soulagés (`treatsSymptom`).",
        "query": PREFIXES + """SELECT ?medLabel ?prescription (GROUP_CONCAT(DISTINCT ?symOut; SEPARATOR=", ") AS ?relievedSymptoms) WHERE {
  ?med rdfs:subClassOf ?rRx .
  ?rRx a owl:Restriction ; owl:onProperty :requiresPrescription ; owl:hasValue ?prescription .
  ?med rdfs:label ?medLabel . FILTER(LANG(?medLabel) = "en")
  OPTIONAL {
    ?med rdfs:subClassOf ?rSym .
    ?rSym a owl:Restriction ; owl:onProperty :treatsSymptom ; owl:someValuesFrom ?sym .
    ?sym rdfs:label ?symLabel . FILTER(LANG(?symLabel) = "en")
  }
  BIND(COALESCE(?symLabel, "—") AS ?symOut)
}
GROUP BY ?medLabel ?prescription
ORDER BY DESC(?prescription) ?medLabel""",
        "query_en": PREFIXES + """SELECT ?medLabel ?prescription (GROUP_CONCAT(DISTINCT ?symOut; SEPARATOR=", ") AS ?relievedSymptoms) WHERE {
  ?med rdfs:subClassOf ?rRx .
  ?rRx a owl:Restriction ; owl:onProperty :requiresPrescription ; owl:hasValue ?prescription .
  ?med rdfs:label ?medLabel . FILTER(LANG(?medLabel) = "en")
  OPTIONAL {
    ?med rdfs:subClassOf ?rSym .
    ?rSym a owl:Restriction ; owl:onProperty :treatsSymptom ; owl:someValuesFrom ?sym .
    ?sym rdfs:label ?symLabel . FILTER(LANG(?symLabel) = "en")
  }
  BIND(COALESCE(?symLabel, "—") AS ?symOut)
}
GROUP BY ?medLabel ?prescription
ORDER BY DESC(?prescription) ?medLabel""",
        "query_fr": PREFIXES + """SELECT ?medLabel ?ordonnance (GROUP_CONCAT(DISTINCT ?symOut; SEPARATOR=", ") AS ?symptomesSoulages) WHERE {
  ?med rdfs:subClassOf ?rRx .
  ?rRx a owl:Restriction ; owl:onProperty :requiresPrescription ; owl:hasValue ?ordonnance .
  ?med rdfs:label ?medLabel . FILTER(LANG(?medLabel) = "fr")
  OPTIONAL {
    ?med rdfs:subClassOf ?rSym .
    ?rSym a owl:Restriction ; owl:onProperty :treatsSymptom ; owl:someValuesFrom ?sym .
    ?sym rdfs:label ?symLabel . FILTER(LANG(?symLabel) = "fr")
  }
  BIND(COALESCE(?symLabel, "—") AS ?symOut)
}
GROUP BY ?medLabel ?ordonnance
ORDER BY DESC(?ordonnance) ?medLabel""",
    },
    {
        "id": "q10_patient_diagnoses_prescriptions",
        "title": "10. Patient records: confirmed diagnosis and prescriptions",
        "title_en": "10. Patient records: confirmed diagnosis and prescriptions",
        "title_fr": "10. Dossiers patients : diagnostic posé et prescriptions",
        "description": "Queries `diagnosedWith` and `prescribedMedication` on hospitalized patients (ABox).",
        "description_en": "Queries `diagnosedWith` and `prescribedMedication` on hospitalized patients (ABox).",
        "description_fr": "Interroge `diagnosedWith` et `prescribedMedication` sur les patients hospitalisés (ABox).",
        "query": PREFIXES + """SELECT ?name ?diagnosisLabel (GROUP_CONCAT(DISTINCT ?medLabel; SEPARATOR=", ") AS ?prescriptions) WHERE {
  ?p a :Patient ;
     :patientName ?name ;
     :diagnosedWith ?disInst ;
     :prescribedMedication ?medInst .
  ?disInst a ?disCls .
  ?disCls rdfs:label ?diagnosisLabel . FILTER(LANG(?diagnosisLabel) = "en")
  ?medInst a ?medCls .
  ?medCls rdfs:label ?medLabel . FILTER(LANG(?medLabel) = "en")
}
GROUP BY ?name ?diagnosisLabel
ORDER BY ?name""",
        "query_en": PREFIXES + """SELECT ?name ?diagnosisLabel (GROUP_CONCAT(DISTINCT ?medLabel; SEPARATOR=", ") AS ?prescriptions) WHERE {
  ?p a :Patient ;
     :patientName ?name ;
     :diagnosedWith ?disInst ;
     :prescribedMedication ?medInst .
  ?disInst a ?disCls .
  ?disCls rdfs:label ?diagnosisLabel . FILTER(LANG(?diagnosisLabel) = "en")
  ?medInst a ?medCls .
  ?medCls rdfs:label ?medLabel . FILTER(LANG(?medLabel) = "en")
}
GROUP BY ?name ?diagnosisLabel
ORDER BY ?name""",
        "query_fr": PREFIXES + """SELECT ?nom ?diagnosticLabel (GROUP_CONCAT(DISTINCT ?medLabel; SEPARATOR=", ") AS ?prescriptions) WHERE {
  ?p a :Patient ;
     :patientName ?nom ;
     :diagnosedWith ?disInst ;
     :prescribedMedication ?medInst .
  ?disInst a ?disCls .
  ?disCls rdfs:label ?diagnosticLabel . FILTER(LANG(?diagnosticLabel) = "fr")
  ?medInst a ?medCls .
  ?medCls rdfs:label ?medLabel . FILTER(LANG(?medLabel) = "fr")
}
GROUP BY ?nom ?diagnosticLabel
ORDER BY ?nom""",
    },
]
