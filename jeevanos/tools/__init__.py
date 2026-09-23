"""Tools package for JeevanOS Tool Gateway."""

from jeevanos.tools.search import search_schemes, search_healthcare_facilities, search_education_opportunities
from jeevanos.tools.maps import find_nearby_facilities, get_route_guidance
from jeevanos.tools.documents import parse_document, verify_document_fields
from jeevanos.tools.calculator import calculate_emi, analyze_budget, calculate_loan_apr
from jeevanos.tools.calendar import schedule_event, get_upcoming_deadlines
from jeevanos.tools.notifications import send_notification
from jeevanos.tools.voice import synthesize_speech, transcribe_audio

__all__ = [
    "search_schemes",
    "search_healthcare_facilities",
    "search_education_opportunities",
    "find_nearby_facilities",
    "get_route_guidance",
    "parse_document",
    "verify_document_fields",
    "calculate_emi",
    "analyze_budget",
    "calculate_loan_apr",
    "schedule_event",
    "get_upcoming_deadlines",
    "send_notification",
    "synthesize_speech",
    "transcribe_audio",
]
