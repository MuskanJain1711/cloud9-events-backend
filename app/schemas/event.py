from pydantic import BaseModel, Field
from datetime import date, datetime
from uuid import UUID
from typing import Optional, List
from decimal import Decimal
from app.schemas.enums import PlanningTier, DurationType

class EventBase(BaseModel):
    event_type: str = Field(..., examples=["Birthday Party", "Corporate Solo / Swadesi"])
    event_date: date = Field(..., examples=["2026-11-28"])
    location: str = Field(..., description="Corresponds to location coordinates / venue", examples=["Taj Lake Palace, Udaipur"])
    guest_count: int = Field(..., gt=0, examples=[200])
    budget: Decimal = Field(..., ge=0, examples=[5000000.00])
    
    # Newly expanded fields from upgrade scripts
    planning_tier: PlanningTier = Field(default=PlanningTier.PREMIUM_STANDARD)
    duration: DurationType = Field(default=DurationType.ONE_DAY)
    time_of_day: Optional[str] = Field(None, examples=["Sunset Soirée (04:00 PM - 08:00 PM)"])
    budget_flexibility_threshold: int = Field(default=10, description="Percentage threshold e.g. 10 for +/- 10%")
    calculated_scale_index: Optional[str] = Field(None, description="Auto-calculated scale from guests/budget")
    special_addons: Optional[List[str]] = Field(default=None, description="Array of special add-on strings")
    timeline_health: int = Field(default=100, ge=0, le=100)
    status: str = Field(default="Drafting")
    
    # Wizard details
    venue_name: Optional[str] = Field(None, examples=["Taj Lake Palace, Udaipur"])
    catering_style: Optional[str] = Field(None, examples=["Grand Royal Rajputana Banquet (₹7,500/pax)"])
    decoration_theme: Optional[str] = Field(None, examples=["Extravagant Crystal Canopy & Floral Cascades"])
    entertainment_level: Optional[str] = Field(None, examples=["Symphony Orchestra & Classical Ensemble"])

class EventCreate(EventBase):
    user_id: UUID = Field(..., description="The user_id of the organizer")

class EventUpdate(BaseModel):
    event_type: Optional[str] = None
    event_date: Optional[date] = None
    location: Optional[str] = None
    guest_count: Optional[int] = Field(None, gt=0)
    budget: Optional[Decimal] = Field(None, ge=0)
    planning_tier: Optional[PlanningTier] = None
    duration: Optional[DurationType] = None
    time_of_day: Optional[str] = None
    budget_flexibility_threshold: Optional[int] = None
    calculated_scale_index: Optional[str] = None
    special_addons: Optional[List[str]] = None
    timeline_health: Optional[int] = Field(None, ge=0, le=100)
    status: Optional[str] = None
    venue_name: Optional[str] = None
    catering_style: Optional[str] = None
    decoration_theme: Optional[str] = None
    entertainment_level: Optional[str] = None

class EventResponse(EventBase):
    event_id: UUID
    user_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
