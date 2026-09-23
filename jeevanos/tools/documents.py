"""Document Extraction, OCR Parsing, and Field Validation Tool.

Parses government documents, certificates, and medical reports.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional


def parse_document(
    content: str,
    doc_type_hint: Optional[str] = None
) -> Dict[str, Any]:
    """Extracts key attributes from plain text or OCR transcripts of certificates/reports."""
    doc_type = doc_type_hint or "UNKNOWN"
    text = content.strip()
    extracted: Dict[str, Any] = {
        "detected_doc_type": doc_type,
        "is_valid": True,
        "fields": {},
        "missing_fields": [],
        "warnings": [],
    }

    # Aadhaar detection
    aadhaar_match = re.search(r"\b\d{4}\s?\d{4}\s?\d{4}\b", text)
    if aadhaar_match or "aadhaar" in text.lower() or "uidai" in text.lower():
        extracted["detected_doc_type"] = "Aadhaar"
        if aadhaar_match:
            raw_num = aadhaar_match.group(0).replace(" ", "")
            # Mask first 8 digits for privacy and safety
            extracted["fields"]["aadhaar_number_masked"] = f"XXXX-XXXX-{raw_num[-4:]}"
        else:
            extracted["warnings"].append("Aadhaar mentioned but 12-digit number could not be read clearly.")

    # Income Certificate detection (e.g. Karnataka Nadakacheri RD number)
    rd_match = re.search(r"\bRD\d{10,15}\b", text, re.IGNORECASE)
    income_match = re.search(r"(?:annual\s+income|income)[:\s]*(?:rs\.?|inr|₹)?\s*([0-9,]+)", text, re.IGNORECASE)
    if rd_match or income_match or "income certificate" in text.lower() or "nadakacheri" in text.lower():
        extracted["detected_doc_type"] = "Income certificate"
        if rd_match:
            extracted["fields"]["rd_number"] = rd_match.group(0).upper()
        if income_match:
            inc_val = float(income_match.group(1).replace(",", ""))
            extracted["fields"]["annual_income"] = inc_val
            extracted["fields"]["income_band"] = "BPL" if inc_val <= 120000 else ("EWS" if inc_val <= 250000 else "APL")

    # Ration Card detection
    ration_match = re.search(r"\b(?:ration|bpl|antyodaya|apl)\s*(?:card)?\s*(?:no\.?|number)?[:\s]*([a-z0-9\-]+)", text, re.IGNORECASE)
    if ration_match or "ration card" in text.lower() or "ahora" in text.lower():
        if extracted["detected_doc_type"] == "UNKNOWN":
            extracted["detected_doc_type"] = "Ration card"
        extracted["fields"]["card_type"] = "BPL" if "bpl" in text.lower() else "APL"

    # Medical Report / Discharge Summary detection
    if any(k in text.lower() for k in ["hospital", "diagnosis", "opd", "patient", "prescription", "rx"]):
        if extracted["detected_doc_type"] == "UNKNOWN":
            extracted["detected_doc_type"] = "Medical report"
        extracted["fields"]["has_doctor_stamp"] = "dr." in text.lower() or "doctor" in text.lower() or "mbbs" in text.lower()

    return extracted


def verify_document_fields(
    extracted_fields: Dict[str, Any],
    required_fields: List[str]
) -> Dict[str, Any]:
    """Verifies that all mandatory fields are present and valid."""
    missing = [f for f in required_fields if f not in extracted_fields or not extracted_fields[f]]
    return {
        "is_complete": len(missing) == 0,
        "present_fields": list(extracted_fields.keys()),
        "missing_fields": missing,
        "completeness_score": round((len(required_fields) - len(missing)) / max(1, len(required_fields)), 2),
    }
