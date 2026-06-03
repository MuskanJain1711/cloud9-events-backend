from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import Optional
from app.schemas.enums import SuggestionCategory

class AISuggestionBase(BaseModel):
    category: SuggestionCategory = Field(..., description="Category tab mapping", examples=["Theme & Staging"])
    title: str = Field(..., description="Name of suggestion card", examples=["Twilight Transition Protocol"])
    description: Optional[str] = Field(None, examples=["Program dynamic washes to transition from soft amber to deep velvet night sky"])
    is_applied: bool = Field(default=False, description="Flag indicating if the user has applied this suggestion")

class AISuggestionCreate(AISuggestionBase):
    pass

class AISuggestionUpdate(BaseModel):
    is_applied: Optional[bool] = None
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[SuggestionCategory] = None

class AISuggestionResponse(AISuggestionBase):
    id: UUID
    event_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
