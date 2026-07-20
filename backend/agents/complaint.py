"""Complaint Agent - Module 5. Handles complaints, escalation, dissatisfaction."""
from backend.agents.base_agent import BaseAgent


class ComplaintAgent(BaseAgent):
    name = "ComplaintAgent"
    knowledge_sources = None  # search entire knowledge base

    def handle(self, query: str) -> dict:
        result = super().handle(query)
        # Complaints are always flagged for potential human escalation
        result["escalate"] = True
        return result


complaint_agent = ComplaintAgent()
