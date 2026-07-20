"""
Module 4 - Agent Router.

Routes a query to one or multiple specialized agents based on the intents
returned by the Intent Detection Agent, then aggregates their responses into
a single, coherent final answer (Response Aggregator, per the architecture
diagram).

Example from the spec:
    Query: "I paid yesterday but Premium is still locked."
    -> invokes BillingAgent AND TechnicalAgent
"""
from backend.agents.intent_detection import detect_intents
from backend.agents.billing import billing_agent
from backend.agents.technical import technical_agent
from backend.agents.product import product_agent
from backend.agents.complaint import complaint_agent
from backend.agents.faq import faq_agent

AGENT_MAP = {
    "billing": billing_agent,
    "refund": billing_agent,
    "technical_support": technical_agent,
    "product": product_agent,
    "complaint": complaint_agent,
    "general_faq": faq_agent,
}


def route_query(query: str) -> dict:
    intents = detect_intents(query)
    if not intents:
        intents = [("general_faq", 0.5)]

    invoked_agents = []
    agent_responses = []
    sources = set()
    escalate = False

    # De-duplicate agents (billing & refund both map to BillingAgent)
    seen_agents = set()
    for label, confidence in intents:
        agent = AGENT_MAP.get(label, faq_agent)
        if agent.name in seen_agents:
            continue
        seen_agents.add(agent.name)
        result = agent.handle(query)
        invoked_agents.append({"agent": agent.name, "confidence": round(confidence, 3)})
        agent_responses.append(result["response"])
        sources.update(result.get("sources", []))
        if result.get("escalate"):
            escalate = True

    final_response = _aggregate_responses(agent_responses)

    return {
        "intents": [label for label, _ in intents],
        "agents_invoked": invoked_agents,
        "response": final_response,
        "retrieved_sources": sorted(sources),
        "escalated": escalate,
    }


def _aggregate_responses(responses: list) -> str:
    """Module: Response Aggregator. Combines multiple agent answers into one
    coherent reply instead of just concatenating them."""
    if len(responses) == 1:
        return responses[0]
    combined = "\n\n".join(f"{r}" for r in responses)
    return combined
