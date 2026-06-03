from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional

class EventVendorAssignmentBase(BaseModel):
    vendor_id: UUID = Field(..., description="UUID of the vendor")
    ai_match_score: Optional[int] = Field(default=None, ge=0, le=100, description="Match rating score between 0 and 100")
    is_selected: bool = Field(default=True, description="Indicates if this vendor is currently chosen for the event")

class EventVendorAssignmentCreate(EventVendorAssignmentBase):
    pass

class EventVendorAssignmentUpdate(BaseModel):
    is_selected: Optional[bool] = None
    ai_match_score: Optional[int] = Field(None, ge=0, le=100)

class EventVendorAssignmentResponse(EventVendorAssignmentBase):
    id: UUID
    event_id: UUID

    class Config:
        from_attributes = True
