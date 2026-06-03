from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import Optional
from decimal import Decimal

class RecommendationBase(BaseModel):
    venue: Optional[str] = Field(None, examples=["Grand Palace Resort"])
    catering: Optional[str] = Field(None, examples=["Buffet style multi-cuisine catering"])
    decoration_theme: Optional[str] = Field(None, examples=["Vintage Royal Gold"])
    entertainment: Optional[str] = Field(None, examples=["Live Classical Fusion Band"])
    estimated_cost: Optional[Decimal] = Field(None, ge=0, examples=[45000.00])

class RecommendationCreate(RecommendationBase):
    pass

class RecommendationUpdate(BaseModel):
    venue: Optional[str] = None
    catering: Optional[str] = None
    decoration_theme: Optional[str] = None
    entertainment: Optional[str] = None
    estimated_cost: Optional[Decimal] = None

class RecommendationResponse(RecommendationBase):
    recommendation_id: UUID
    event_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
