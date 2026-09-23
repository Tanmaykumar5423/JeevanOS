"""User Context Graph with Field-level Access Control (RBAC).

Section 3 of BUILD FOR BILLIONS: A structured graph representing the user's
identity, education, finance, healthcare, documents, goals, and tasks.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Set
from pydantic import BaseModel, Field


class DocumentNode(BaseModel):
    document_id: str
    doc_type: str  # Aadhaar, Income certificate, Student ID, Ration card, Medical report
    status: str = "AVAILABLE"  # AVAILABLE, PENDING, EXPIRED, NOT_AVAILABLE
    issued_date: Optional[str] = None
    expiry_date: Optional[str] = None
    verification_hash: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class UserContextGraph(BaseModel):
    user_id: str
    identity: Dict[str, Any] = Field(default_factory=dict)
    education: Dict[str, Any] = Field(default_factory=dict)
    finance: Dict[str, Any] = Field(default_factory=dict)
    healthcare: Dict[str, Any] = Field(default_factory=dict)
    documents: Dict[str, DocumentNode] = Field(default_factory=dict)
    goals: List[Dict[str, Any]] = Field(default_factory=list)
    tasks: List[Dict[str, Any]] = Field(default_factory=list)
    accessibility: Dict[str, Any] = Field(default_factory=dict)

    # Agent RBAC permission definition
    # Maps agent_name -> allowed top-level context sections
    _AGENT_PERMISSIONS: Dict[str, Set[str]] = {
        "orchestrator": {"identity", "education", "finance", "healthcare", "documents", "goals", "tasks", "accessibility"},
        "healthcare": {"identity", "healthcare", "documents", "goals", "tasks", "accessibility"},
        "education": {"identity", "education", "documents", "goals", "tasks"},
        "government": {"identity", "education", "finance", "healthcare", "documents", "goals", "tasks"},
        "finance": {"identity", "finance", "goals", "tasks"},
        "accessibility": {"identity", "accessibility", "goals", "tasks"},
        "life_admin": {"identity", "documents", "goals", "tasks"},
    }

    def get_authorized_context(self, agent_name: str) -> Dict[str, Any]:
        """Returns only the sub-graph fields that the designated agent has authorization to access."""
        allowed_fields = self._AGENT_PERMISSIONS.get(agent_name.lower(), {"identity"})
        full_dict = self.model_dump()
        filtered = {}

        for key in allowed_fields:
            if key in full_dict:
                if key == "documents":
                    # Filter documents based on agent role
                    filtered[key] = self._filter_documents_for_agent(agent_name)
                elif key == "healthcare" and agent_name == "government":
                    # Government only receives healthcare treatment category/need, not detailed clinical notes
                    filtered[key] = {
                        "treatment_category": self.healthcare.get("treatment_category"),
                        "assistance_needed": self.healthcare.get("assistance_needed", True),
                    }
                else:
                    filtered[key] = full_dict[key]

        return filtered

    def _filter_documents_for_agent(self, agent_name: str) -> Dict[str, Any]:
        """Provides document metadata while protecting sensitive data per agent."""
        res = {}
        for doc_id, doc in self.documents.items():
            if agent_name == "education" and doc.doc_type in {"Student ID", "Marksheet", "Bonafide", "Income certificate", "Aadhaar"}:
                res[doc_id] = doc.model_dump()
            elif agent_name == "healthcare" and doc.doc_type in {"Medical report", "Prescription", "Health card", "Aadhaar", "Insurance"}:
                res[doc_id] = doc.model_dump()
            elif agent_name in {"government", "orchestrator", "life_admin"}:
                res[doc_id] = doc.model_dump()
            elif agent_name == "finance" and doc.doc_type in {"Income certificate", "Salary slip", "Bank statement", "Loan document"}:
                res[doc_id] = doc.model_dump()
        return res

    def has_document(self, doc_type: str) -> bool:
        """Checks if a document of the specified type is available and valid."""
        for doc in self.documents.values():
            if doc.doc_type.lower() == doc_type.lower() and doc.status == "AVAILABLE":
                return True
        return False

    def list_available_documents(self) -> List[str]:
        """Returns the list of document types the user currently possesses."""
        return [doc.doc_type for doc in self.documents.values() if doc.status == "AVAILABLE"]

    def add_document(self, doc_type: str, status: str = "AVAILABLE", metadata: Optional[Dict[str, Any]] = None) -> DocumentNode:
        doc_id = f"doc_{doc_type.lower().replace(' ', '_')}"
        doc = DocumentNode(document_id=doc_id, doc_type=doc_type, status=status, metadata=metadata or {})
        self.documents[doc_id] = doc
        return doc

    def add_goal(self, goal_title: str, target_date: Optional[str] = None, category: str = "general") -> Dict[str, Any]:
        goal = {
            "goal_id": f"goal_{len(self.goals) + 1}",
            "title": goal_title,
            "target_date": target_date,
            "category": category,
            "status": "ACTIVE",
            "progress_percent": 0.0,
        }
        self.goals.append(goal)
        return goal
