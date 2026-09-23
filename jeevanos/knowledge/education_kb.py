"""Education and Skills Knowledge Base.

Implements Member 2 requirements: Competency benchmarks, learning paths,
adaptive quiz templates, and vocational programs.
"""

from __future__ import annotations

from typing import Any, Dict, List
from pydantic import BaseModel


class SkillBenchmark(BaseModel):
    career_goal: str
    required_competencies: Dict[str, int]  # competency -> required level (0 to 10)
    suggested_curriculum_weeks: int
    prerequisites: List[str]


SKILL_BENCHMARKS: Dict[str, SkillBenchmark] = {
    "ml_engineer": SkillBenchmark(
        career_goal="Machine Learning Engineer / Data Scientist",
        required_competencies={
            "Python Programming": 8,
            "Mathematics & Linear Algebra": 7,
            "Machine Learning Algorithms": 7,
            "Data Preprocessing & SQL": 8,
            "Hands-on Projects & GitHub": 8,
        },
        suggested_curriculum_weeks=12,
        prerequisites=["Basic programming knowledge", "High school mathematics"],
    ),
    "full_stack_developer": SkillBenchmark(
        career_goal="Full-Stack Web Developer",
        required_competencies={
            "HTML & CSS Foundation": 9,
            "JavaScript & TypeScript": 8,
            "Frontend Framework (React/Next.js)": 8,
            "Backend APIs (FastAPI/Node)": 7,
            "Database Design & SQL": 7,
        },
        suggested_curriculum_weeks=10,
        prerequisites=["Logical problem solving"],
    ),
    "healthcare_assistant": SkillBenchmark(
        career_goal="General Duty Healthcare Assistant",
        required_competencies={
            "Patient Care & Hygiene": 9,
            "Vital Signs Monitoring": 8,
            "Medical Terminology Basics": 7,
            "Emergency First Aid": 9,
            "Documentation & Bio-waste": 8,
        },
        suggested_curriculum_weeks=8,
        prerequisites=["10th standard pass"],
    ),
    "electrician_solar_tech": SkillBenchmark(
        career_goal="Solar Technician / Electrical Systems",
        required_competencies={
            "Electrical Safety & PPE": 10,
            "Circuit Schematics Reading": 8,
            "PV Panel Installation": 8,
            "Inverter & Battery Wiring": 8,
            "Troubleshooting & Multimeters": 7,
        },
        suggested_curriculum_weeks=6,
        prerequisites=["10th standard or ITI"],
    ),
}

VOCATIONAL_PROGRAMS: List[Dict[str, Any]] = [
    {
        "program_id": "pmkvy_skill_india",
        "title": "Pradhan Mantri Kaushal Vikas Yojana (PMKVY 4.0)",
        "provider": "National Skill Development Corporation (NSDC)",
        "cost": "100% Free / Government Sponsored",
        "domains": ["IT-ITeS", "Electronics", "Healthcare", "Solar Energy", "Apparel"],
        "certification": "National Skills Qualifications Framework (NSQF) Recognized",
        "placement_support": True,
        "official_url": "https://www.pmkvyofficial.org",
    },
    {
        "program_id": "swayam_nptel",
        "title": "SWAYAM / NPTEL Free Online Certification Courses",
        "provider": "Ministry of Education & IITs / IISc",
        "cost": "Free to learn; nominal ₹1,000 for proctored certificate (fee waiver for SC/ST)",
        "domains": ["Computer Science", "Data Science", "Management", "Engineering"],
        "certification": "AICTE / UGC approved credit transfer",
        "placement_support": False,
        "official_url": "https://swayam.gov.in",
    },
    {
        "program_id": "freecodecamp_google",
        "title": "Google Career Certificates & FreeCodeCamp Open Curricula",
        "provider": "Google & FreeCodeCamp Foundation",
        "cost": "Free (Financial aid available on Coursera for Google Certs)",
        "domains": ["Data Analytics", "Cybersecurity", "IT Support", "Web Development"],
        "certification": "Industry-recognized Digital Badge",
        "placement_support": True,
        "official_url": "https://grow.google/certificates",
    },
]

QUIZ_BANK: Dict[str, List[Dict[str, Any]]] = {
    "Python Programming": [
        {
            "question": "Which data structure is immutable in Python?",
            "options": ["A) list", "B) tuple", "C) dict", "D) set"],
            "correct": "B",
            "explanation": "Tuples cannot be altered after creation, making them immutable.",
            "misconception_guide": "Remember: lists and sets can have elements added/removed; tuples are fixed.",
        },
        {
            "question": "What is the time complexity of looking up a key in a Python dict on average?",
            "options": ["A) O(1)", "B) O(n)", "C) O(log n)", "D) O(n^2)"],
            "correct": "A",
            "explanation": "Python dictionaries use hash tables, giving average O(1) lookup.",
            "misconception_guide": "Don't confuse dict keys with list searches. Dict lookups hash the key instantly.",
        },
    ]
}
