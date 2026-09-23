"""Authoritative Knowledge Base for Central and State Government Schemes.

Implements Member 3 requirements: Scheme discovery, criteria audit,
document prerequisite graphs, and verification sources.
"""

from __future__ import annotations

from typing import Any, Dict, List
from pydantic import BaseModel, Field


class Criterion(BaseModel):
    criterion_id: str
    description: str
    attribute: str  # maps to user_profile / context key
    operator: str  # eq, lte, gte, in, exists, bool
    target_value: Any


class SchemeDefinition(BaseModel):
    scheme_id: str
    title: str
    category: str  # healthcare, education, financial, civic, women, employment
    level: str  # CENTRAL, STATE (Karnataka)
    target_beneficiary: str
    benefits_summary: str
    official_portal: str
    authority: str
    criteria: List[Criterion]
    required_documents: List[str]
    processing_time_days: int = 14
    application_mode: str = "ONLINE"  # ONLINE, CSC_SEVA_SINDHU, DISTRICT_OFFICE


GOVERNMENT_SCHEMES: Dict[str, SchemeDefinition] = {
    "pmjay_ayushman_bharat": SchemeDefinition(
        scheme_id="pmjay_ayushman_bharat",
        title="Ayushman Bharat - PM-JAY (Pradhan Mantri Jan Arogya Yojana)",
        category="healthcare",
        level="CENTRAL",
        target_beneficiary="Vulnerable low-income and BPL families",
        benefits_summary="Cashless health coverage up to ₹5,00,000 per family per year for secondary and tertiary hospitalization.",
        official_portal="https://pmjay.gov.in",
        authority="National Health Authority (NHA)",
        criteria=[
            Criterion(criterion_id="c1", description="Household classified under low-income or BPL/SECC", attribute="income_band", operator="in", target_value=["BPL", "LOW_INCOME", "EWS"]),
            Criterion(criterion_id="c2", description="Must hold verified Ration Card (BPL/Antyodaya)", attribute="has_ration_card", operator="bool", target_value=True),
        ],
        required_documents=["Aadhaar", "Ration card", "Income certificate"],
        processing_time_days=3,
        application_mode="ONLINE",
    ),
    "arogya_karnataka": SchemeDefinition(
        scheme_id="arogya_karnataka",
        title="Ayushman Bharat - Arogya Karnataka (AB-ARK)",
        category="healthcare",
        level="STATE",
        target_beneficiary="Residents of Karnataka requiring treatment at government or empaneled hospitals",
        benefits_summary="Free treatment up to ₹5,00,000/year for eligible (BPL) cardholders in Karnataka; 30% co-pay for general (APL) patients.",
        official_portal="https://arogya.karnataka.gov.in",
        authority="Department of Health & Family Welfare, Govt of Karnataka",
        criteria=[
            Criterion(criterion_id="c1", description="Resident of Karnataka state", attribute="state", operator="eq", target_value="Karnataka"),
            Criterion(criterion_id="c2", description="Patient requires specialized medical care or hospitalization", attribute="needs_treatment", operator="bool", target_value=True),
        ],
        required_documents=["Aadhaar", "Ration card", "Doctor referral letter"],
        processing_time_days=1,
        application_mode="ONLINE",
    ),
    "karnataka_ssp_postmatric": SchemeDefinition(
        scheme_id="karnataka_ssp_postmatric",
        title="Karnataka State Scholarship Portal (SSP) Post-Matric Scholarship",
        category="education",
        level="STATE",
        target_beneficiary="Karnataka post-matric students (PUC, Diploma, Degree, PG)",
        benefits_summary="Complete tuition fee reimbursement and maintenance allowance directly to student bank account (DBT).",
        official_portal="https://ssp.postmatric.karnataka.gov.in",
        authority="Social Welfare & Backward Classes Dept, Karnataka",
        criteria=[
            Criterion(criterion_id="c1", description="Currently enrolled in a recognized college/university in Karnataka", attribute="is_student", operator="bool", target_value=True),
            Criterion(criterion_id="c2", description="Family annual income under ₹2,50,000", attribute="annual_income", operator="lte", target_value=250000),
            Criterion(criterion_id="c3", description="Karnataka domicile", attribute="state", operator="eq", target_value="Karnataka"),
        ],
        required_documents=["Aadhaar", "Income certificate", "Caste certificate", "Student ID", "Bank passbook"],
        processing_time_days=30,
        application_mode="ONLINE",
    ),
    "nsp_postmatric": SchemeDefinition(
        scheme_id="nsp_postmatric",
        title="National Scholarship Portal (NSP) Central Sector Scheme",
        category="education",
        level="CENTRAL",
        target_beneficiary="Meritorious low-income college & university students across India",
        benefits_summary="Financial assistance of ₹12,000/year for graduation and ₹20,000/year for post-graduation.",
        official_portal="https://scholarships.gov.in",
        authority="Ministry of Education, Government of India",
        criteria=[
            Criterion(criterion_id="c1", description="Enrolled in regular college degree program", attribute="is_student", operator="bool", target_value=True),
            Criterion(criterion_id="c2", description="Family income less than ₹4,50,000 per annum", attribute="annual_income", operator="lte", target_value=450000),
        ],
        required_documents=["Aadhaar", "Income certificate", "Student ID", "Previous Marksheet", "Bank passbook"],
        processing_time_days=45,
        application_mode="ONLINE",
    ),
    "karnataka_yuva_nidhi": SchemeDefinition(
        scheme_id="karnataka_yuva_nidhi",
        title="Karnataka Yuva Nidhi Scheme (Unemployment Livelihood Support)",
        category="financial",
        level="STATE",
        target_beneficiary="Unemployed graduates and diploma holders residing in Karnataka",
        benefits_summary="₹3,000 per month for degree holders and ₹1,500 per month for diploma holders for up to 2 years.",
        official_portal="https://sevasindhugs.karnataka.gov.in",
        authority="Department of Skill Development, Govt of Karnataka",
        criteria=[
            Criterion(criterion_id="c1", description="Resident of Karnataka", attribute="state", operator="eq", target_value="Karnataka"),
            Criterion(criterion_id="c2", description="Graduated with degree or diploma and unemployed for 180+ days", attribute="unemployed_graduate", operator="bool", target_value=True),
        ],
        required_documents=["Aadhaar", "Degree certificate", "Bank passbook"],
        processing_time_days=15,
        application_mode="ONLINE",
    ),
    "gruha_lakshmi": SchemeDefinition(
        scheme_id="gruha_lakshmi",
        title="Karnataka Gruha Lakshmi Scheme",
        category="women",
        level="STATE",
        target_beneficiary="Female head of family in Karnataka BPL/APL/Antyodaya households",
        benefits_summary="Direct cash assistance of ₹2,000 per month directly to woman's Aadhaar-seeded bank account.",
        official_portal="https://sevasindhugs.karnataka.gov.in",
        authority="Women and Child Development Department, Karnataka",
        criteria=[
            Criterion(criterion_id="c1", description="Resident of Karnataka", attribute="state", operator="eq", target_value="Karnataka"),
            Criterion(criterion_id="c2", description="Female head of household listed on ration card", attribute="female_head_of_family", operator="bool", target_value=True),
        ],
        required_documents=["Aadhaar", "Ration card", "Bank passbook"],
        processing_time_days=14,
        application_mode="ONLINE",
    ),
    "national_family_benefit": SchemeDefinition(
        scheme_id="national_family_benefit",
        title="National Family Benefit Scheme (NFBS)",
        category="financial",
        level="CENTRAL",
        target_beneficiary="BPL family in case of primary breadwinner's demise or severe crisis",
        benefits_summary="Lump sum assistance of ₹20,000 for emergency household stability.",
        official_portal="https://nsap.nic.in",
        authority="Ministry of Rural Development, Govt of India",
        criteria=[
            Criterion(criterion_id="c1", description="BPL household", attribute="income_band", operator="in", target_value=["BPL", "LOW_INCOME"]),
            Criterion(criterion_id="c2", description="Loss of livelihood or primary breadwinner hardship", attribute="livelihood_loss", operator="bool", target_value=True),
        ],
        required_documents=["Income certificate", "Ration card", "Aadhaar"],
        processing_time_days=21,
        application_mode="CSC_SEVA_SINDHU",
    ),
}
