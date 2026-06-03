from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client
from uuid import UUID
from datetime import datetime, timezone
from typing import List

from app.supabase_client import get_supabase
from app.schemas.ai_orchestration import AIOrchestrationCreate, AIOrchestrationResponse, AIOrchestrationUpdate

router = APIRouter(prefix="/events/{event_id}/orchestrations", tags=["AI Agent Orchestrations"])

@router.post("", response_model=AIOrchestrationResponse, status_code=status.HTTP_201_CREATED)
def create_or_update_orchestration(event_id: UUID, orchestration: AIOrchestrationCreate, db: Client = Depends(get_supabase)):
    try:
        # Check event existence
        event_check = db.table("events").select("event_id").eq("event_id", str(event_id)).execute()
        if not event_check.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )

        # Check if this agent's status record already exists for the event
        existing = db.table("ai_orchestrations")\
            .select("id")\
            .eq("event_id", str(event_id))\
            .eq("agent_name", orchestration.agent_name)\
            .execute()

        if existing.data:
            # Update
            response = db.table("ai_orchestrations").update({
                "agent_status": orchestration.agent_status,
                "is_completed": orchestration.is_completed,
                "last_run": datetime.now(timezone.utc).isoformat()
            }).eq("id", existing.data[0]["id"]).execute()
        else:
            # Create
            response = db.table("ai_orchestrations").insert({
                "event_id": str(event_id),
                "agent_name": orchestration.agent_name,
                "agent_status": orchestration.agent_status,
                "is_completed": orchestration.is_completed,
                "last_run": datetime.now(timezone.utc).isoformat()
            }).execute()

        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to record orchestration status"
            )
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.get("", response_model=List[AIOrchestrationResponse])
def get_ai_orchestrations(event_id: UUID, db: Client = Depends(get_supabase)):
    try:
        response = db.table("ai_orchestrations")\
            .select("*")\
            .eq("event_id", str(event_id))\
            .execute()
        return response.data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.put("/{orchestration_id}", response_model=AIOrchestrationResponse)
def update_orchestration_status(
    event_id: UUID,
    orchestration_id: UUID,
    orch_update: AIOrchestrationUpdate,
    db: Client = Depends(get_supabase)
):
    try:
        existing = db.table("ai_orchestrations").select("*").eq("id", str(orchestration_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Orchestration status record not found"
            )

        if existing.data[0]["event_id"] != str(event_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Record does not belong to the specified event"
            )

        update_data = {k: v for k, v in orch_update.model_dump(exclude_unset=True).items() if v is not None}
        if update_data:
            update_data["last_run"] = datetime.now(timezone.utc).isoformat()

        if not update_data:
            return existing.data[0]

        response = db.table("ai_orchestrations").update(update_data).eq("id", str(orchestration_id)).execute()
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )
