from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client
from uuid import UUID
from typing import List

from app.supabase_client import get_supabase
from app.schemas.schedule import ScheduleCreate, ScheduleResponse, ScheduleUpdate

router = APIRouter(prefix="/events/{event_id}/schedules", tags=["Schedules"])

@router.post("", response_model=ScheduleResponse, status_code=status.HTTP_201_CREATED)
def create_schedule_item(event_id: UUID, item: ScheduleCreate, db: Client = Depends(get_supabase)):
    try:
        # Verify event exists
        event_check = db.table("events").select("event_id").eq("event_id", str(event_id)).execute()
        if not event_check.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Event with ID {event_id} not found"
            )

        # Insert schedule activity
        response = db.table("schedules").insert({
            "event_id": str(event_id),
            "activity": item.activity,
            "activity_time": item.activity_time.strftime("%H:%M:%S")
        }).execute()

        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save schedule item"
            )
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.get("", response_model=List[ScheduleResponse])
def get_schedule(event_id: UUID, db: Client = Depends(get_supabase)):
    try:
        # Verify event exists
        event_check = db.table("events").select("event_id").eq("event_id", str(event_id)).execute()
        if not event_check.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Event with ID {event_id} not found"
            )

        response = db.table("schedules").select("*").eq("event_id", str(event_id)).order("activity_time").execute()
        return response.data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.put("/{schedule_id}", response_model=ScheduleResponse)
def update_schedule_item(
    event_id: UUID,
    schedule_id: UUID,
    item_update: ScheduleUpdate,
    db: Client = Depends(get_supabase)
):
    try:
        # Check if schedule exists and matches the event_id
        existing = db.table("schedules").select("*").eq("schedule_id", str(schedule_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Schedule item not found"
            )
        
        if existing.data[0]["event_id"] != str(event_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Schedule item does not belong to the specified event"
            )

        update_data = {k: v for k, v in item_update.model_dump(exclude_unset=True).items() if v is not None}
        if "activity_time" in update_data and update_data["activity_time"] is not None:
            update_data["activity_time"] = update_data["activity_time"].strftime("%H:%M:%S")

        if not update_data:
            return existing.data[0]

        response = db.table("schedules").update(update_data).eq("schedule_id", str(schedule_id)).execute()
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.delete("/{schedule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_schedule_item(event_id: UUID, schedule_id: UUID, db: Client = Depends(get_supabase)):
    try:
        existing = db.table("schedules").select("*").eq("schedule_id", str(schedule_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Schedule item not found"
            )

        if existing.data[0]["event_id"] != str(event_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Schedule item does not belong to the specified event"
            )

        db.table("schedules").delete().eq("schedule_id", str(schedule_id)).execute()
        return
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )
