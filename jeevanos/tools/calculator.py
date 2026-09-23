"""Financial Calculator Tool for EMI, Budgeting, and Predatory APR Detection.

Provides mathematical precision for Member 4: Financial Inclusion Agent.
"""

from __future__ import annotations

import math
from typing import Any, Dict


def calculate_emi(
    principal: float,
    annual_interest_rate_pct: float,
    tenure_months: int
) -> Dict[str, Any]:
    """Calculates Equated Monthly Installment (EMI) on reducing balance."""
    if principal <= 0 or tenure_months <= 0:
        return {"error": "Principal and tenure must be positive"}

    monthly_rate = (annual_interest_rate_pct / 100.0) / 12.0

    if monthly_rate == 0:
        emi = principal / tenure_months
        total_payment = principal
        total_interest = 0.0
    else:
        emi = (principal * monthly_rate * ((1 + monthly_rate) ** tenure_months)) / (
            ((1 + monthly_rate) ** tenure_months) - 1
        )
        total_payment = emi * tenure_months
        total_interest = total_payment - principal

    return {
        "principal": principal,
        "annual_interest_rate_pct": annual_interest_rate_pct,
        "tenure_months": tenure_months,
        "monthly_emi": round(emi, 2),
        "total_payment": round(total_payment, 2),
        "total_interest": round(total_interest, 2),
        "interest_ratio_pct": round((total_interest / total_payment) * 100.0, 1),
    }


def analyze_budget(
    monthly_income: float,
    essential_expenses: float,
    discretionary_expenses: float = 0.0,
    debt_obligations: float = 0.0,
) -> Dict[str, Any]:
    """Evaluates household cash flow against low-income survival and savings guidelines."""
    total_outflow = essential_expenses + discretionary_expenses + debt_obligations
    available_cash = monthly_income - total_outflow
    savings_rate_pct = (available_cash / monthly_income * 100.0) if monthly_income > 0 else 0.0
    dti_ratio = (debt_obligations / monthly_income) if monthly_income > 0 else 1.0

    deficit = available_cash < 0
    risk_level = "HIGH" if deficit or dti_ratio > 0.45 else ("MEDIUM" if dti_ratio > 0.3 else "LOW")

    return {
        "monthly_income": monthly_income,
        "essential_expenses": essential_expenses,
        "discretionary_expenses": discretionary_expenses,
        "debt_obligations": debt_obligations,
        "total_outflow": total_outflow,
        "available_cash": round(available_cash, 2),
        "savings_rate_pct": round(savings_rate_pct, 1),
        "debt_to_income_ratio": round(dti_ratio, 2),
        "is_deficit": deficit,
        "risk_level": risk_level,
        "recommendation": (
            "URGENT: Household expenses exceed income. Prioritize debt restructuring and government income assistance."
            if deficit else
            "Healthy cashflow. Allocate 15-20% of surplus to build an emergency fund of at least ₹15,000."
        ),
    }


def calculate_loan_apr(
    principal_quoted: float,
    disbursed_amount: float,
    repayment_amount: float,
    tenure_days: int
) -> Dict[str, Any]:
    """Calculates actual effective Annual Percentage Rate (APR) to expose predatory loan apps.

    Example: Quoted ₹10,000, disbursed ₹7,500, repay ₹11,000 in 7 days.
    Real fee = ₹3,500 on ₹7,500 for 7 days -> APR > 2400%!
    """
    if disbursed_amount <= 0 or tenure_days <= 0:
        return {"error": "Disbursed amount and tenure must be positive"}

    total_cost_to_borrower = repayment_amount - disbursed_amount
    interest_for_period = total_cost_to_borrower / disbursed_amount
    periods_per_year = 365.0 / tenure_days
    simple_annual_apr = interest_for_period * periods_per_year * 100.0

    is_predatory = (simple_annual_apr > 36.0) or (tenure_days < 30) or (disbursed_amount < principal_quoted * 0.85)

    return {
        "principal_quoted": principal_quoted,
        "disbursed_amount": disbursed_amount,
        "upfront_deduction": round(principal_quoted - disbursed_amount, 2),
        "repayment_amount": repayment_amount,
        "total_borrowing_cost": round(total_cost_to_borrower, 2),
        "tenure_days": tenure_days,
        "effective_annual_apr_pct": round(simple_annual_apr, 1),
        "is_predatory": is_predatory,
        "rbi_compliant": simple_annual_apr <= 36.0 and tenure_days >= 60,
        "verdict": (
            "PREDATORY LOAN WARNING: This offer charges an effective annual rate of "
            f"{int(simple_annual_apr)}%, drastically violating RBI Fair Practices guidelines. Do NOT accept."
            if is_predatory else
            "Standard credit terms within RBI banking norms."
        ),
    }
