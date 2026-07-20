"""Product Agent - Module 5. Handles features, pricing, comparisons, availability."""
from backend.agents.base_agent import BaseAgent


class ProductAgent(BaseAgent):
    name = "ProductAgent"
    knowledge_sources = ["Products.pdf", "Pricing.pdf"]


product_agent = ProductAgent()
