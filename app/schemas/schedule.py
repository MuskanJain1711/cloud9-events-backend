from pydantic import BaseModel, Field
from datetime import time
from uuid import UUID
from typing import Optional

class ScheduleBase(BaseModel):
    activity: str = Field(..., examples=["Guest Arrival and Welcome Drinks", "Cake Cutting Ceremony"])
    activity_time: time = Field(..., description="Time of the activity", examples=["18:30:00"])

class ScheduleCreate(ScheduleBase):
    pass

class ScheduleUpdate(BaseModel):
    activity: Optional[str] = None
    activity_time: Optional[time] = None

class ScheduleResponse(ScheduleBase):
    schedule_id: UUID
    event_id: UUID

    class Config:
        from_attributes = True
        json_encoders = {
            time: lambda v: v.strftime("%H:%M:%S")
        }
        json_schema_extra = {
            "example": {
                "schedule_id": "a5b3c4d5-e6f7-8901-2345-678901234567",
                "event_id": "b6038e8-a571-4154-b00f-eea683468137",
                "activity": "Welcome Drinks",
                "activity_time": "18:30:00"
            }
        }
