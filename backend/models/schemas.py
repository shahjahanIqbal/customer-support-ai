"""Pydantic models shared across the API layer."""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field


# ---------- Auth ----------
class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_name: str


# ---------- Chat ----------
class ChatRequest(BaseModel):
    session_id: str
    message: str


class AgentTrace(BaseModel):
    agent: str
    confidence: float


class ChatResponse(BaseModel):
    session_id: str
    response: str
    intents: List[str]
    agents_invoked: List[AgentTrace]
    retrieved_sources: List[str] = Field(default_factory=list)
    escalated: bool = False
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ConversationTurn(BaseModel):
    session_id: str
    user_message: str
    ai_response: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ConversationHistory(BaseModel):
    session_id: str
    turns: List[ConversationTurn]


# ---------- Analytics ----------
class AnalyticsSummary(BaseModel):
    total_conversations: int
    agent_usage: dict
    avg_response_time_ms: float
    escalation_rate: float
