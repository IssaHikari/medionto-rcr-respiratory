"""
Semantic Clinical Diagnostic Reasoning Engine.

Combines OWL DL taxonomic subsumption, mereological `affects o partOf` propagation,
defined-class classification, and contraindication-aware medication recommendation.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Set, Any, Optional

from src.ontology_manager import OntologyManager, DiseaseProfile


@dataclass
class PatientInput:
    symptoms: List[str]
    risk_factors: List[str]
    age: Optional[int] = None
    patient_name: str = "Patient Anonyme"


class DiagnosticEngine:
    """Performs explainable semantic diagnostic reasoning using the OWL ontology."""

    def __init__(self, manager: OntologyManager):
        self.om = manager

    def _expand_symptoms_with_ancestors(self, symptoms: List[str]) -> Set[str]:
        expanded = set(symptoms)
        for s in symptoms:
            cls = self.om.onto[s]
            if cls:
                for anc in cls.ancestors():
                    if anc.name not in {"Thing", "Symptom", "UpperAirwaySymptom", "LowerAirwaySymptom", "SystemicSymptom"}:
                        expanded.add(anc.name)
        return expanded

    def _infer_demographic_risks(self, inp: PatientInput, lang: str = "en") -> tuple[List[str], List[str]]:
        """Apply simple age threshold rules to enrich OWL risk factor facts."""
        extra_risks: List[str] = []
        trace: List[str] = []
        is_fr = lang == "fr"

        if inp.age is not None:
            if inp.age >= 65 and "ElderlyAge" not in inp.risk_factors:
                extra_risks.append("ElderlyAge")
                if is_fr:
                    trace.append(f"Règle démographique : Âge {inp.age} ans >= 65 -> inférence du facteur de risque `ElderlyAge`.")
                else:
                    trace.append(f"Demographic rule: Age {inp.age} yrs >= 65 -> inferred risk factor `ElderlyAge`.")
            elif inp.age <= 14 and "Childhood" not in inp.risk_factors:
                extra_risks.append("Childhood")
                if is_fr:
                    trace.append(f"Règle démographique : Âge {inp.age} ans <= 14 -> inférence du facteur de risque `Childhood`.")
                else:
                    trace.append(f"Demographic rule: Age {inp.age} yrs <= 14 -> inferred risk factor `Childhood`.")

        return extra_risks, trace

    def _score_disease(
        self,
        disease: DiseaseProfile,
        patient_symptoms_raw: Set[str],
        patient_symptoms_expanded: Set[str],
        patient_risks: Set[str],
    ) -> Dict[str, Any]:
        # Match symptoms directly or via OWL taxonomic subsumption
        matched_symptoms: List[str] = []

        for ds in disease.symptoms:
            # Exact match or patient has subclass of ds (e.g. DryCough matches Cough)
            ds_cls = self.om.onto[ds]
            ds_descendants = {c.name for c in ds_cls.descendants()} if ds_cls else {ds}
            if ds in patient_symptoms_expanded or (patient_symptoms_raw & ds_descendants):
                matched_symptoms.append(ds)

        # Simple, interpretable percentage: matched disease symptoms / total disease symptoms
        if disease.symptoms:
            confidence = round(100.0 * len(matched_symptoms) / len(disease.symptoms), 1)
        else:
            confidence = 0.0

        # Risk factor alignment (used only for display and tie-breaking)
        matched_risks = [rf for rf in disease.risk_factors if rf in patient_risks]

        return {
            "disease": disease.name,
            "label_fr": disease.label_fr,
            "label_en": disease.label_en,
            "snomed_code": disease.snomed_code,
            "icd10_code": disease.icd10_code,
            "confidence": confidence,
            "matched_symptoms": matched_symptoms,
            "matched_symptoms_en": [self.om.concepts[s].label_en for s in matched_symptoms if s in self.om.concepts],
            "matched_symptoms_fr": [self.om.concepts[s].label_fr for s in matched_symptoms if s in self.om.concepts],
            "missing_symptoms": [s for s in disease.symptoms if s not in matched_symptoms],
            "matched_risks": matched_risks,
            "matched_risks_en": [self.om.concepts[r].label_en for r in matched_risks if r in self.om.concepts],
            "matched_risks_fr": [self.om.concepts[r].label_fr for r in matched_risks if r in self.om.concepts],
            "inferred_types": disease.inferred_types,
            "direct_organs": disease.direct_organs,
            "inferred_organs": disease.inferred_organs,
            "inferred_organs_en": [self.om.concepts[o].label_en for o in disease.inferred_organs if o in self.om.concepts],
            "inferred_organs_fr": [self.om.concepts[o].label_fr for o in disease.inferred_organs if o in self.om.concepts],
            "pathogens": disease.pathogens,
            "pathogens_en": [self.om.concepts[p].label_en for p in disease.pathogens if p in self.om.concepts],
            "pathogens_fr": [self.om.concepts[p].label_fr for p in disease.pathogens if p in self.om.concepts],
            "medications": disease.medications,
            "is_contagious": disease.is_contagious,
            "typical_duration_days": disease.typical_duration_days,
            "clinical_guideline": disease.clinical_guideline,
            "clinical_guideline_en": disease.clinical_guideline_en or disease.clinical_guideline,
            "clinical_guideline_fr": disease.clinical_guideline_fr or disease.clinical_guideline,
        }

    def _matched_relieved_symptoms(self, med_name: str, patient_sym_set: Set[str]) -> List[str]:
        """Return symptoms targeted by `treatsSymptom` that match the patient's symptoms (incl. OWL subsumption)."""
        targets = self.om.medication_symptom_relief.get(med_name, [])
        if not targets:
            return []
        matched: List[str] = []
        for ps in sorted(patient_sym_set):
            ps_cls = self.om.onto[ps]
            ps_anc = {a.name for a in ps_cls.ancestors()} if ps_cls else {ps}
            if any(t == ps or t in ps_anc for t in targets):
                matched.append(ps)
        return matched

    def diagnose(self, inp: PatientInput, lang: str = "en") -> Dict[str, Any]:
        lang = "fr" if lang == "fr" else "en"
        is_fr = lang == "fr"
        extra_risk, trace = self._infer_demographic_risks(inp, lang=lang)
        all_symptoms = sorted(set(inp.symptoms))
        all_risks = sorted(set(inp.risk_factors) | set(extra_risk))

        expanded_symptoms = self._expand_symptoms_with_ancestors(all_symptoms)
        patient_sym_set = set(all_symptoms)
        patient_risk_set = set(all_risks)

        # OWL EquivalentClass classification
        inferred_patient_classes = self.om._classify_patient_owl(expanded_symptoms)
        for pc in inferred_patient_classes:
            pc_label = (
                (self.om.concepts[pc].label_fr if is_fr else self.om.concepts[pc].label_en)
                if pc in self.om.concepts
                else pc
            )
            if is_fr:
                trace.append(f"Classification OWL EquivalentClass : Patient classé comme `{pc}` ({pc_label}).")
            else:
                trace.append(f"OWL EquivalentClass classification: Patient classified as `{pc}` ({pc_label}).")

        # Score all diseases
        scored: List[Dict[str, Any]] = []
        for disease in self.om.diseases.values():
            res = self._score_disease(disease, patient_sym_set, expanded_symptoms, patient_risk_set)
            if res["matched_symptoms"]:
                scored.append(res)

        scored.sort(
            key=lambda x: (x["confidence"], len(x["matched_symptoms"]), len(x["matched_risks"])),
            reverse=True,
        )
        top_diagnoses = scored[:5]

        # Reasoning trace for top diagnosis
        recommended_meds: List[Dict[str, Any]] = []
        blocked_meds: List[Dict[str, Any]] = []
        stewardship_note = None

        if top_diagnoses:
            best = top_diagnoses[0]
            best_label = best["label_fr"] if is_fr else best["label_en"]
            if is_fr:
                trace.append(
                    f"Hypothèse principale : `{best['disease']}` ({best_label}, SNOMED {best['snomed_code']}) "
                    f"avec un score sémantique de {best['confidence']}%."
                )
            else:
                trace.append(
                    f"Top hypothesis: `{best['disease']}` ({best_label}, SNOMED {best['snomed_code']}) "
                    f"with a symptom match score of {best['confidence']}%."
                )
            inferred_only_organs = [o for o in best["inferred_organs"] if o not in best["direct_organs"]]
            if inferred_only_organs:
                if is_fr:
                    trace.append(
                        f"Propagation méréologique (`affects o partOf -> affects`) : "
                        f"l'atteinte de {', '.join(best['direct_organs'])} infère l'atteinte de {', '.join(inferred_only_organs)}."
                    )
                else:
                    trace.append(
                        f"Mereological propagation (`affects o partOf -> affects`): "
                        f"involvement of {', '.join(best['direct_organs'])} infers involvement of {', '.join(inferred_only_organs)}."
                    )

            if "ViralRespiratoryDisease" in best["inferred_types"] and "BacterialRespiratoryDisease" not in best["inferred_types"]:
                if is_fr:
                    stewardship_note = (
                        "Bon usage des antibiotiques : la pathologie principale est classée `ViralRespiratoryDisease` ; "
                        "une antibiothérapie probabiliste n'est pas indiquée en première intention."
                    )
                else:
                    stewardship_note = (
                        "Antibiotic stewardship: the primary condition is classified as `ViralRespiratoryDisease`; "
                        "empiric antibiotic therapy is not indicated as first-line treatment."
                    )
                trace.append(stewardship_note)

            if best.get("is_contagious"):
                if is_fr:
                    trace.append(
                        f"Mesure d'hygiène (`isContagious = true`) : pathologie contagieuse "
                        f"(durée typique : {best.get('typical_duration_days')} jours) ; isolement / gestes barrières recommandés."
                    )
                else:
                    trace.append(
                        f"Hygiene measure (`isContagious = true`): contagious condition "
                        f"(typical duration: {best.get('typical_duration_days')} days); isolation and barrier precautions recommended."
                    )
            elif best.get("typical_duration_days") is not None:
                if is_fr:
                    trace.append(
                        f"Profil évolutif (`isContagious = false`) : pathologie non contagieuse "
                        f"(durée typique : {best.get('typical_duration_days')} jours)."
                    )
                else:
                    trace.append(
                        f"Clinical course (`isContagious = false`): non-contagious condition "
                        f"(typical duration: {best.get('typical_duration_days')} days)."
                    )
            guideline_text = best.get("clinical_guideline_fr") if is_fr else best.get("clinical_guideline_en")
            if guideline_text:
                if is_fr:
                    trace.append(f"Recommandation clinique (`clinicalGuideline`) : {guideline_text}")
                else:
                    trace.append(f"Clinical guideline (`clinicalGuideline`): {guideline_text}")

            # Evaluate candidate medications for top diagnosis (with treatsSymptom & requiresPrescription)
            for med_name in best["medications"]:
                med_info = self.om.concepts.get(med_name)
                contras = self.om.medication_contraindications.get(med_name, [])
                active_contras = [c for c in contras if c in patient_risk_set]
                relieved_targets = self.om.medication_symptom_relief.get(med_name, [])
                relieved_patient = self._matched_relieved_symptoms(med_name, patient_sym_set)
                requires_rx = self.om.medication_requires_prescription.get(med_name)
                if is_fr:
                    role = (
                        "Traitement symptomatique (treatsSymptom)"
                        if relieved_targets
                        else "Traitement étiologique / de fond"
                    )
                else:
                    role = (
                        "Symptomatic treatment (treatsSymptom)"
                        if relieved_targets
                        else "Etiologic / maintenance treatment"
                    )
                relieved_en = [self.om.concepts[s].label_en for s in relieved_patient if s in self.om.concepts]
                relieved_fr = [self.om.concepts[s].label_fr for s in relieved_patient if s in self.om.concepts]
                if active_contras:
                    contra_labels = [
                        (self.om.concepts[c].label_fr if is_fr else self.om.concepts[c].label_en)
                        for c in active_contras if c in self.om.concepts
                    ]
                    reason = (
                        f"Contre-indiqué avec : {', '.join(contra_labels)}"
                        if is_fr
                        else f"Contraindicated with: {', '.join(contra_labels)}"
                    )
                    blocked_meds.append({
                        "name": med_name,
                        "label_en": med_info.label_en if med_info else med_name,
                        "label_fr": med_info.label_fr if med_info else med_name,
                        "snomed_code": med_info.snomed_code if med_info else None,
                        "requires_prescription": requires_rx,
                        "relieved_symptoms": relieved_patient,
                        "relieved_symptoms_en": relieved_en,
                        "relieved_symptoms_fr": relieved_fr,
                        "reason": reason,
                    })
                    if is_fr:
                        trace.append(f"Alerte sécurité médicamenteuse : `{med_name}` écarté (contre-indication : {', '.join(active_contras)}).")
                    else:
                        trace.append(f"Medication safety alert: `{med_name}` excluded (contraindication: {', '.join(active_contras)}).")
                else:
                    recommended_meds.append({
                        "name": med_name,
                        "label_en": med_info.label_en if med_info else med_name,
                        "label_fr": med_info.label_fr if med_info else med_name,
                        "snomed_code": med_info.snomed_code if med_info else None,
                        "requires_prescription": requires_rx,
                        "relieved_symptoms": relieved_patient,
                        "relieved_symptoms_en": relieved_en,
                        "relieved_symptoms_fr": relieved_fr,
                        "role": role,
                    })
                    if relieved_patient:
                        relief_labels = ", ".join(relieved_fr if is_fr else relieved_en)
                        if is_fr:
                            trace.append(f"Soulagement symptomatique (`treatsSymptom`) : `{med_name}` cible {relief_labels}.")
                        else:
                            trace.append(f"Symptom relief (`treatsSymptom`): `{med_name}` targets {relief_labels}.")

            recommended_meds.sort(key=lambda m: (len(m["relieved_symptoms"]), 1 if m["requires_prescription"] else 0), reverse=True)

        owl_patient_assertions = {
            "diagnosedWith": top_diagnoses[0]["disease"] if top_diagnoses else None,
            "prescribedMedication": [m["name"] for m in recommended_meds],
        }

        return {
            "lang": lang,
            "patient_name": inp.patient_name,
            "age": inp.age,
            "input_symptoms": all_symptoms,
            "input_symptoms_en": [self.om.concepts[s].label_en for s in all_symptoms if s in self.om.concepts],
            "input_symptoms_fr": [self.om.concepts[s].label_fr for s in all_symptoms if s in self.om.concepts],
            "input_risk_factors": all_risks,
            "input_risk_factors_en": [self.om.concepts[r].label_en for r in all_risks if r in self.om.concepts],
            "input_risk_factors_fr": [self.om.concepts[r].label_fr for r in all_risks if r in self.om.concepts],
            "inferred_patient_classes": inferred_patient_classes,
            "differential_diagnoses": top_diagnoses,
            "recommended_medications": recommended_meds,
            "contraindicated_medications": blocked_meds,
            "owl_patient_assertions": owl_patient_assertions,
            "stewardship_note": stewardship_note,
            "reasoning_trace": trace,
        }
