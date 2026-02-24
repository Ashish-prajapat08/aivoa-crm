# Pydantic schemas will go here
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class InteractionCreate(BaseModel):
    hcp_name: str
    interaction_type: str
    interaction_date: datetime
    interaction_time: Optional[str] = None
    attendees: Optional[str] = None
    topics_discussed: str
    materials_shared: Optional[List[Dict[str, Any]]] = None
    samples_distributed: Optional[List[Dict[str, Any]]] = None
    sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[List[Dict[str, Any]]] = None


class InteractionUpdate(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    interaction_date: Optional[datetime] = None
    interaction_time: Optional[str] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[List[Dict[str, Any]]] = None
    samples_distributed: Optional[List[Dict[str, Any]]] = None
    sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[List[Dict[str, Any]]] = None


class InteractionResponse(InteractionCreate):
    id: int
    summary: Optional[str] = None
    extracted_entities: Optional[Dict[str, Any]] = None
    sentiment_score: Optional[float] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChatMessage(BaseModel):
    message: str
    conversation_history: Optional[List[Dict[str, str]]] = []


class ChatResponse(BaseModel):
    response: str
    interaction_data: Optional[Dict[str, Any]] = None
    action: Optional[str] = None


class HCPCreate(BaseModel):
    name: str
    specialty: Optional[str] = None
    hospital: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class HCPResponse(HCPCreate):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True