"""Finance Knowledge Base for Budgeting, Literacy, and Predatory Loan Detection.

Implements Member 4 requirements: RBI digital lending norms, predatory red flags,
low-income budget ratios, and financial concept explainers.
"""

from __future__ import annotations

from typing import Any, Dict, List
from pydantic import BaseModel


class PredatoryRedFlag(BaseModel):
    flag_id: str
    indicator: str
    severity: str  # CRITICAL, HIGH, MEDIUM
    rbi_violation: str
    plain_explanation: str


PREDATORY_LOAN_INDICATORS: List[PredatoryRedFlag] = [
    PredatoryRedFlag(
        flag_id="excessive_interest_rate",
        indicator="Interest rate quoted above 36% APR or daily rate (e.g. 0.5% to 1% per day)",
        severity="CRITICAL",
        rbi_violation="RBI Usurious Lending Guidelines / Fair Practices Code",
        plain_explanation="A 1% daily interest rate equals 365% annual interest. Official banks and NBFCs charge 10% to 24% per year.",
    ),
    PredatoryRedFlag(
        flag_id="upfront_fee_deduction",
        indicator="Deducting high processing fees upfront from disbursed loan (e.g. deducting ₹3,000 from a ₹10,000 loan)",
        severity="CRITICAL",
        rbi_violation="RBI Digital Lending Directive Clause 5 (Disbursement must be net of taxes only)",
        plain_explanation="Predatory apps give you ₹7,000 but force you to repay ₹10,000 plus interest within 7 days.",
    ),
    PredatoryRedFlag(
        flag_id="contact_permission_demand",
        indicator="Mobile app demands permissions to access phone contacts, gallery, or camera for loan approval",
        severity="HIGH",
        rbi_violation="RBI Guidelines on Digital Lending 2022 (Access to mobile phone resources prohibited)",
        plain_explanation="Unlicensed apps steal your contact list to blackmail or harass your family if payment is delayed.",
    ),
    PredatoryRedFlag(
        flag_id="short_tenure_trap",
        indicator="Repayment tenure of 7 days to 15 days",
        severity="HIGH",
        rbi_violation="Google Play Financial Services Policy & RBI Microfinance Guidelines",
        plain_explanation="Legitimate loans offer minimum 60 to 90 days. 7-day loans are designed to force repeat borrowing cycles.",
    ),
    PredatoryRedFlag(
        flag_id="missing_kfs",
        indicator="No Key Fact Statement (KFS) provided before loan agreement",
        severity="MEDIUM",
        rbi_violation="Mandatory RBI Key Fact Statement (KFS) Circular 2024",
        plain_explanation="Every legal lender is legally obligated to show you a standardized 1-page summary of all fees and exact APR.",
    ),
]

FINANCIAL_GUIDELINES: Dict[str, Any] = {
    "budgeting_rule_low_income": {
        "essentials_pct": 60.0,      # Food, rent, utilities, basic healthcare
        "debt_and_savings_pct": 25.0, # Debt repayment and emergency buffer
        "flexible_pct": 15.0,         # Education, clothing, livelihood tools
    },
    "emergency_fund_target_months": 3,
    "safe_debt_to_income_ratio": 0.40,  # Max 40% of income should go toward loan EMIs
}

FINANCIAL_LITERACY_TOPICS: Dict[str, Dict[str, str]] = {
    "apr_vs_flat_rate": {
        "title": "Flat Interest Rate vs Reducing Balance (APR)",
        "explanation": (
            "A 'flat rate' of 10% actually costs almost 18% to 20% in real APR! "
            "With flat interest, you keep paying interest on money you have already repaid. "
            "Always ask the lender for the 'Annual Percentage Rate' (APR) or reducing balance rate."
        ),
        "metaphor": "It is like paying rent on an entire building even after you moved out of 3 floors.",
    },
    "emi_structure": {
        "title": "Equated Monthly Installment (EMI)",
        "explanation": (
            "Each EMI consists of two parts: principal (the borrowed amount) and interest (the fee). "
            "In early months, most of your payment goes toward interest. In later months, most goes toward principal."
        ),
        "metaphor": "Think of it as slicing a cake: the first slices are the baker's fee, the rest is your cake.",
    },
    "health_insurance_basics": {
        "title": "Cashless Health Insurance & Pre-existing Waiting Period",
        "explanation": (
            "Health schemes like Ayushman Bharat (PM-JAY) and Arogya Karnataka are cashless: "
            "the hospital bills the government directly up to ₹5 Lakhs. You do not need to pay out-of-pocket and claim later."
        ),
        "metaphor": "Like an admission ticket that covers your entire hospital stay without needing cash at the counter.",
    },
}
