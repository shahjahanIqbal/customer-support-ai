"""FAQ Agent - Module 5. Handles company policies, general questions, contact info."""
from backend.agents.base_agent import BaseAgent


class FAQAgent(BaseAgent):
    name = "FAQAgent"
    knowledge_sources = ["FAQ.pdf", "ShippingPolicy.pdf", "Warranty.pdf"]


faq_agent = FAQAgent()
