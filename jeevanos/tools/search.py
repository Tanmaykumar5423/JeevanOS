"""Search tools for Schemes, Healthcare Facilities, and Educational Opportunities."""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from jeevanos.knowledge.government_kb import GOVERNMENT_SCHEMES, SchemeDefinition
from jeevanos.knowledge.healthcare_kb import HEALTHCARE_RESOURCES, HealthcareFacility
from jeevanos.knowledge.education_kb import VOCATIONAL_PROGRAMS


def search_schemes(
    query: Optional[str] = None,
    category: Optional[str] = None,
    state: Optional[str] = None,
    income_band: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Searches the verified government scheme database with multi-field filters."""
    results = []
    q = (query or "").lower()

    for scheme in GOVERNMENT_SCHEMES.values():
        match = True
        if category and category.lower() != "all" and scheme.category != category.lower():
            match = False
        if state and scheme.level == "STATE" and "karnataka" not in state.lower():
            # State mismatch
            match = False
        if q:
            text_corpus = f"{scheme.title} {scheme.benefits_summary} {scheme.target_beneficiary} {scheme.category}".lower()
            if q not in text_corpus:
                match = False

        if match:
            results.append(scheme.model_dump())

    return results


def search_healthcare_facilities(
    specialty: Optional[str] = None,
    city: str = "Bengaluru",
    state: str = "Karnataka",
    emergency_only: bool = False,
) -> List[Dict[str, Any]]:
    """Searches public and subsidized hospitals by specialty and location."""
    results = []
    spec = (specialty or "").lower()

    for facility in HEALTHCARE_RESOURCES:
        if emergency_only and not facility.has_emergency_ward:
            continue
        if city.lower() not in facility.city.lower():
            continue

        if spec:
            matched_spec = any(spec in s.lower() for s in facility.specialties)
            if not matched_spec and "general" not in spec:
                continue

        results.append(facility.model_dump())

    return results


def search_education_opportunities(
    interest: Optional[str] = None,
    max_budget: Optional[float] = None,
) -> List[Dict[str, Any]]:
    """Searches vocational programs, scholarships, and free skill initiatives."""
    results = []
    intr = (interest or "").lower()

    for prog in VOCATIONAL_PROGRAMS:
        match = True
        if intr:
            domains_str = " ".join(prog["domains"]).lower()
            if intr not in prog["title"].lower() and intr not in domains_str:
                match = False
        if max_budget is not None and max_budget <= 0 and "free" not in prog["cost"].lower():
            match = False

        if match:
            results.append(prog)

    return results
