from pydantic import BaseModel
from typing import Optional, List
from datetime import date, time


class HCPCreate(BaseModel):
    name: str
    specialty: Optional[str] = None
    institution: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class HCPResponse(BaseModel):
    id: int
    name: str
    specialty: Optional[str] = None
    institution: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

    class Config:
        from_attributes = True


class MaterialSharedSchema(BaseModel):
    material_name: str
    material_type: Optional[str] = None


class SampleDistributedSchema(BaseModel):
    sample_name: str
    quantity: int = 1


class InteractionCreate(BaseModel):
    hcp_name: str
    interaction_type: str = "Meeting"
    interaction_date: date
    interaction_time: time
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    sentiment: str = "neutral"
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    materials: Optional[List[MaterialSharedSchema]] = []
    samples: Optional[List[SampleDistributedSchema]] = []


class InteractionUpdate(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    interaction_date: Optional[date] = None
    interaction_time: Optional[time] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None


class InteractionResponse(BaseModel):
    id: int
    hcp_name: str
    interaction_type: str
    interaction_date: date
    interaction_time: time
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    sentiment: str
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    ai_summary: Optional[str] = None
    ai_suggested_followups: Optional[list] = None
    materials: List[MaterialSharedSchema] = []
    samples: List[SampleDistributedSchema] = []

    class Config:
        from_attributes = True


class ChatMessage(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    interaction_data: Optional[dict] = None
    action: Optional[str] = None
