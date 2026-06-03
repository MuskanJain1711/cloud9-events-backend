from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import Optional

class AIOrchestrationBase(BaseModel):
    agent_name: str = Field(..., description="Name of the agent e.g. Budget AI, Vendor Liaison, Timeline Sync", examples=["Budget AI"])
    agent_status: str = Field(..., description="Progress status log e.g. Calibration 100%, Negotiation 20%", examples=["Calibration 100%"])
    is_completed: bool = Field(default=False, description="Flag indicating if the agent's work is completed")

class AIOrchestrationCreate(AIOrchestrationBase):
    pass

class AIOrchestrationUpdate(BaseModel):
    agent_status: Optional[str] = None
    is_completed: Optional[bool] = None

class AIOrchestrationResponse(AIOrchestrationBase):
    id: UUID
    event_id: UUID
    last_run: datetime

    class Config:
        from_attributes = True
