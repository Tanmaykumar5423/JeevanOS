"""Healthcare Knowledge Base for Resource Navigation, Public Facilities, and Triage.

Implements Member 1 requirements: Directory of public hospitals, emergency helplines,
triage protocols, and appointment preparation checklists.
"""

from __future__ import annotations

from typing import Any, Dict, List
from pydantic import BaseModel


class HealthcareFacility(BaseModel):
    facility_id: str
    name: str
    type: str  # GOVERNMENT_TERTIARY, DISTRICT_HOSPITAL, SPECIALIZED_INSTITUTE, COMMUNITY_HEALTH_CENTRE
    location: str
    city: str
    state: str
    specialties: List[str]
    has_emergency_ward: bool = True
    ayushman_empaneled: bool = True
    contact_phone: str
    estimated_cost: str = "Free or highly subsidized under AB-ARK / PM-JAY"


HEALTHCARE_RESOURCES: List[HealthcareFacility] = [
    HealthcareFacility(
        facility_id="vic_hosp_blr",
        name="Victoria Hospital & BMCRI (Bangalore Medical College & Research Institute)",
        type="GOVERNMENT_TERTIARY",
        location="Fort, Krishna Rajendra Road",
        city="Bengaluru",
        state="Karnataka",
        specialties=["General Medicine", "Emergency & Trauma", "Surgery", "Oncology", "Cardiology"],
        has_emergency_ward=True,
        ayushman_empaneled=True,
        contact_phone="080-26701150",
    ),
    HealthcareFacility(
        facility_id="bowring_blr",
        name="Bowring and Lady Curzon Hospital",
        type="GOVERNMENT_TERTIARY",
        location="Shivajinagar, Lady Curzon Road",
        city="Bengaluru",
        state="Karnataka",
        specialties=["General Medicine", "Pediatrics", "Gynecology", "ENT", "Orthopedics"],
        has_emergency_ward=True,
        ayushman_empaneled=True,
        contact_phone="080-25591325",
    ),
    HealthcareFacility(
        facility_id="nimhans_blr",
        name="NIMHANS (National Institute of Mental Health and Neurosciences)",
        type="SPECIALIZED_INSTITUTE",
        location="Hosur Road",
        city="Bengaluru",
        state="Karnataka",
        specialties=["Neurology", "Neurosurgery", "Psychiatry", "De-addiction"],
        has_emergency_ward=True,
        ayushman_empaneled=True,
        contact_phone="080-26995000",
    ),
    HealthcareFacility(
        facility_id="kc_general_blr",
        name="K.C. General Hospital",
        type="DISTRICT_HOSPITAL",
        location="Malleswaram 5th Cross",
        city="Bengaluru",
        state="Karnataka",
        specialties=["General Medicine", "Dialysis", "Maternity", "General Surgery"],
        has_emergency_ward=True,
        ayushman_empaneled=True,
        contact_phone="080-23341771",
    ),
    HealthcareFacility(
        facility_id="kidwai_blr",
        name="Kidwai Memorial Institute of Oncology",
        type="SPECIALIZED_INSTITUTE",
        location="Dr. M. H. Marigowda Road",
        city="Bengaluru",
        state="Karnataka",
        specialties=["Oncology", "Radiotherapy", "Chemotherapy", "Palliative Care"],
        has_emergency_ward=True,
        ayushman_empaneled=True,
        contact_phone="080-26094000",
    ),
]

EMERGENCY_SERVICES: Dict[str, str] = {
    "National Emergency Unified Number": "112",
    "Medical Emergency / Ambulance Service": "108",
    "State Health Information Helpline": "104",
    "Tele-MANAS Mental Health Support": "14416",
    "Women's Safety Helpline": "1091",
}

APPOINTMENT_CHECKLIST_TEMPLATE = [
    "Government ID card (Aadhaar or Voter ID)",
    "Ration card (BPL/Antyodaya) for fee exemptions and scheme claim",
    "Previous medical records, discharge summaries, and diagnostic scans",
    "Doctor referral slip or primary consultation receipt if available",
    "Current list of all medications and supplements taken",
]

QUESTIONS_FOR_DOCTOR_TEMPLATE = [
    "What is the preliminary diagnosis or potential cause of these symptoms?",
    "Are there generic or subsidized medication alternatives available?",
    "Can these investigations and treatments be covered under Ayushman Bharat or Arogya Karnataka?",
    "What specific warning signs or symptoms should prompt immediate emergency care?",
    "When is the required follow-up checkup?",
]
