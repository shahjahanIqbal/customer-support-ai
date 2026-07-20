"""Module 2/3/4 - Chat REST endpoints. Ties together intent detection, the
agent router, RAG retrieval, and conversation memory."""
import time
from fastapi import APIRouter
from backend.models.schemas import ChatRequest, ChatResponse, AgentTrace, ConversationHistory, ConversationTurn
from backend.agents.router import route_query
from backend.database.mongo_client import save_turn, get_history

router = APIRouter(prefix="/api/chat", tags=["Chat"])


@router.post("/message", response_model=ChatResponse)
def send_message(payload: ChatRequest):
    start = time.time()
    result = route_query(payload.message)
    save_turn(payload.session_id, payload.message, result["response"])
    return ChatResponse(
        session_id=payload.session_id,
        response=result["response"],
        intents=result["intents"],
        agents_invoked=[AgentTrace(**a) for a in result["agents_invoked"]],
        retrieved_sources=result["retrieved_sources"],
        escalated=result["escalated"],
    )


@router.get("/history/{session_id}", response_model=ConversationHistory)
def conversation_history(session_id: str):
    turns = get_history(session_id)
    return ConversationHistory(
        session_id=session_id,
        turns=[
            ConversationTurn(
                session_id=session_id,
                user_message=t["user_message"],
                ai_response=t["ai_response"],
                timestamp=t["timestamp"],
            )
            for t in turns
        ],
    )
