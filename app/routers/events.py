from fastapi import APIRouter, Depends, HTTPException, status, Query
from supabase import Client
from uuid import UUID
from typing import List, Optional

from app.supabase_client import get_supabase
from app.schemas.event import EventCreate, EventResponse, EventUpdate

router = APIRouter(prefix="/events", tags=["Events"])

@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(event: EventCreate, db: Client = Depends(get_supabase)):
    try:
        # Verify user exists first
        user_check = db.table("users").select("user_id").eq("user_id", str(event.user_id)).execute()
        if not user_check.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"User with user_id {event.user_id} does not exist"
            )

        insert_payload = {
            "user_id": str(event.user_id),
            "event_type": event.event_type,
            "event_date": str(event.event_date),
            "location": event.location,
            "guest_count": event.guest_count,
            "budget": float(event.budget),
            "planning_tier": event.planning_tier.value,
            "duration": event.duration.value,
            "time_of_day": event.time_of_day,
            "budget_flexibility_threshold": event.budget_flexibility_threshold,
            "calculated_scale_index": event.calculated_scale_index,
            "special_addons": event.special_addons,
            "timeline_health": event.timeline_health,
            "status": event.status,
            "venue_name": event.venue_name,
            "catering_style": event.catering_style,
            "decoration_theme": event.decoration_theme,
            "entertainment_level": event.entertainment_level
        }

        # Insert event
        response = db.table("events").insert(insert_payload).execute()

        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create event"
            )
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.get("", response_model=List[EventResponse])
def list_events(user_id: Optional[UUID] = Query(None, description="Filter events by user ID"), db: Client = Depends(get_supabase)):
    try:
        query = db.table("events").select("*")
        if user_id:
            query = query.eq("user_id", str(user_id))
        
        response = query.execute()
        return response.data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: UUID, db: Client = Depends(get_supabase)):
    try:
        response = db.table("events").select("*").eq("event_id", str(event_id)).execute()
        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.put("/{event_id}", response_model=EventResponse)
def update_event(event_id: UUID, event_update: EventUpdate, db: Client = Depends(get_supabase)):
    try:
        # Check if event exists
        existing = db.table("events").select("*").eq("event_id", str(event_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )

        update_data = {k: v for k, v in event_update.model_dump(exclude_unset=True).items() if v is not None}
        if "event_date" in update_data:
            update_data["event_date"] = str(update_data["event_date"])
        if "budget" in update_data:
            update_data["budget"] = float(update_data["budget"])
        if "planning_tier" in update_data:
            update_data["planning_tier"] = update_data["planning_tier"].value
        if "duration" in update_data:
            update_data["duration"] = update_data["duration"].value

        if not update_data:
            return existing.data[0]

        response = db.table("events").update(update_data).eq("event_id", str(event_id)).execute()
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(event_id: UUID, db: Client = Depends(get_supabase)):
    try:
        existing = db.table("events").select("event_id").eq("event_id", str(event_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )

        db.table("events").delete().eq("event_id", str(event_id)).execute()
        return
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )
