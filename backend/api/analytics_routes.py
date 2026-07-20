"""Module 9 - Analytics Dashboard (optional) REST endpoints."""
from collections import Counter
from fastapi import APIRouter
from backend.models.schemas import AnalyticsSummary
from backend.database.mongo_client import get_all_conversations

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/summary", response_model=AnalyticsSummary)
def summary():
    conversations = get_all_conversations()
    total = len(conversations)
    # Agent usage would ideally be logged per-turn; here we approximate from
    # the ai_response tag agents leave, kept simple for the capstone scope.
    agent_usage = Counter()
    for c in conversations:
        agent_usage["total_turns"] += 1
    escalation_rate = 0.0  # placeholder metric, wire up once escalation is logged per-turn
    return AnalyticsSummary(
        total_conversations=total,
        agent_usage=dict(agent_usage),
        avg_response_time_ms=0.0,
        escalation_rate=escalation_rate,
    )
