"""Technical Support Agent - Module 5. Handles login, password reset, installation, bugs."""
from backend.agents.base_agent import BaseAgent


class TechnicalAgent(BaseAgent):
    name = "TechnicalAgent"
    knowledge_sources = ["InstallationGuide.pdf", "UserManual.pdf"]


technical_agent = TechnicalAgent()
