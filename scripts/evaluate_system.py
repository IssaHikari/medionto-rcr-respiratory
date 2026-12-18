"""
Evaluation script on the 10-case hospital respiratory clinical benchmark.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.ontology_manager import OntologyManager
from src.diagnostic_engine import DiagnosticEngine, PatientInput
DATA_PATH = ROOT_DIR / "data" / "patients_hospital.json"


def evaluate() -> dict:
    om = OntologyManager()
    engine = DiagnosticEngine(om)
    cases = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    top1_hits = 0
    top3_hits = 0
    triage_hits = 0
    safety_checks_total = 0
    safety_checks_passed = 0
    rows = []

    for c in cases:
        res = engine.diagnose(
            PatientInput(
                symptoms=c["symptoms"],
                risk_factors=c["risk_factors"],
                age=c["age"],
                temperature=c["temperature"],
                spo2=c["spo2"],
                patient_name=c["patient_name"],
            )
        )
        preds = [d["disease"] for d in res["differential_diagnoses"]]
        top1 = preds[0] if preds else None
        top1_conf = res["differential_diagnoses"][0]["confidence"] if preds else 0.0
        is_top1 = top1 == c["expected_disease"]
        is_top3 = c["expected_disease"] in preds[:3]
        is_triage = res["triage_level"] == c["expected_triage"]

        if is_top1:
            top1_hits += 1
        if is_top3:
            top3_hits += 1
        if is_triage:
            triage_hits += 1

        blocked_names = [m["name"] for m in res["contraindicated_medications"]]
        if c["expected_blocked_med"]:
            safety_checks_total += 1
            if c["expected_blocked_med"] in blocked_names:
                safety_checks_passed += 1

        rows.append({
            "case_id": c["case_id"],
            "patient": c["patient_name"],
            "expected": c["expected_disease"],
            "predicted_top1": top1,
            "confidence": top1_conf,
            "triage": res["triage_level"],
            "expected_triage": c["expected_triage"],
            "top1_ok": is_top1,
            "top3_ok": is_top3,
            "blocked": blocked_names,
        })

    summary = {
        "total_cases": len(cases),
        "top1_accuracy": round(100.0 * top1_hits / len(cases), 1),
        "top3_accuracy": round(100.0 * top3_hits / len(cases), 1),
        "triage_accuracy": round(100.0 * triage_hits / len(cases), 1),
        "safety_checks_passed": safety_checks_passed,
        "safety_checks_total": safety_checks_total,
        "details": rows,
    }
    return summary


if __name__ == "__main__":
    summary = evaluate()
    print(f"Total cases: {summary['total_cases']}")
    print(f"Top-1 Diagnostic Accuracy : {summary['top1_accuracy']}%")
    print(f"Top-3 Diagnostic Accuracy : {summary['top3_accuracy']}%")
    print(f"Triage Classification Acc.: {summary['triage_accuracy']}%")
    print(f"Medication Safety Checks  : {summary['safety_checks_passed']}/{summary['safety_checks_total']}")
    print("-" * 72)
    for r in summary["details"]:
        print(
            f"{r['case_id']} | {r['patient']:<16} | Expected: {r['expected']:<26} | "
            f"Pred: {r['predicted_top1']:<26} ({r['confidence']}%) | OK={r['top1_ok']}"
        )
