"""Domain Knowledge bases for Government Schemes, Healthcare, Education, and Finance."""

from jeevanos.knowledge.government_kb import GOVERNMENT_SCHEMES, SchemeDefinition
from jeevanos.knowledge.healthcare_kb import HEALTHCARE_RESOURCES, EMERGENCY_SERVICES
from jeevanos.knowledge.education_kb import SKILL_BENCHMARKS, VOCATIONAL_PROGRAMS
from jeevanos.knowledge.finance_kb import PREDATORY_LOAN_INDICATORS, FINANCIAL_GUIDELINES

__all__ = [
    "GOVERNMENT_SCHEMES",
    "SchemeDefinition",
    "HEALTHCARE_RESOURCES",
    "EMERGENCY_SERVICES",
    "SKILL_BENCHMARKS",
    "VOCATIONAL_PROGRAMS",
    "PREDATORY_LOAN_INDICATORS",
    "FINANCIAL_GUIDELINES",
]
