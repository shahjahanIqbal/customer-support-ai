"""Billing Agent - Module 5. Handles payment, subscription, invoice, refund queries."""
from backend.agents.base_agent import BaseAgent


class BillingAgent(BaseAgent):
    name = "BillingAgent"
    knowledge_sources = ["RefundPolicy.pdf", "Pricing.pdf"]


billing_agent = BillingAgent()
