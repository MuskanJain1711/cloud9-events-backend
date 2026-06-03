from fastapi import APIRouter, Depends, HTTPException, status, Query
from supabase import Client
from uuid import UUID
from typing import List, Optional

from app.supabase_client import get_supabase
from app.schemas.ai_suggestion import AISuggestionCreate, AISuggestionResponse, AISuggestionUpdate
from app.schemas.enums import SuggestionCategory

router = APIRouter(prefix="/events/{event_id}/suggestions", tags=["AI Suggestions Hub"])

@router.post("", response_model=AISuggestionResponse, status_code=status.HTTP_201_CREATED)
def create_suggestion(event_id: UUID, suggestion: AISuggestionCreate, db: Client = Depends(get_supabase)):
    try:
        # Check event existence
        event_check = db.table("events").select("event_id").eq("event_id", str(event_id)).execute()
        if not event_check.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )

        # Insert suggestion
        response = db.table("ai_suggestions_hub").insert({
            "event_id": str(event_id),
            "category": suggestion.category.value,
            "title": suggestion.title,
            "description": suggestion.description,
            "is_applied": suggestion.is_applied
        }).execute()

        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create suggestion"
            )
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.get("", response_model=List[AISuggestionResponse])
def get_suggestions(
    event_id: UUID,
    category: Optional[SuggestionCategory] = Query(None, description="Filter suggestions by category tab"),
    db: Client = Depends(get_supabase)
):
    try:
        query = db.table("ai_suggestions_hub").select("*").eq("event_id", str(event_id))
        if category:
            query = query.eq("category", category.value)

        response = query.execute()
        return response.data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.patch("/{suggestion_id}/apply", response_model=AISuggestionResponse)
def apply_suggestion(event_id: UUID, suggestion_id: UUID, db: Client = Depends(get_supabase)):
    try:
        existing = db.table("ai_suggestions_hub").select("*").eq("id", str(suggestion_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Suggestion not found"
            )

        if existing.data[0]["event_id"] != str(event_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Suggestion does not belong to the specified event"
            )

        response = db.table("ai_suggestions_hub")\
            .update({"is_applied": True})\
            .eq("id", str(suggestion_id))\
            .execute()
            
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.put("/{suggestion_id}", response_model=AISuggestionResponse)
def update_suggestion(
    event_id: UUID,
    suggestion_id: UUID,
    sug_update: AISuggestionUpdate,
    db: Client = Depends(get_supabase)
):
    try:
        existing = db.table("ai_suggestions_hub").select("*").eq("id", str(suggestion_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Suggestion not found"
            )

        if existing.data[0]["event_id"] != str(event_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Suggestion does not belong to the specified event"
            )

        update_data = {k: v for k, v in sug_update.model_dump(exclude_unset=True).items() if v is not None}
        if "category" in update_data:
            update_data["category"] = update_data["category"].value

        if not update_data:
            return existing.data[0]

        response = db.table("ai_suggestions_hub").update(update_data).eq("id", str(suggestion_id)).execute()
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.delete("/{suggestion_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_suggestion(event_id: UUID, suggestion_id: UUID, db: Client = Depends(get_supabase)):
    try:
        existing = db.table("ai_suggestions_hub").select("*").eq("id", str(suggestion_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Suggestion not found"
            )

        if existing.data[0]["event_id"] != str(event_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Suggestion does not belong to the specified event"
            )

        db.table("ai_suggestions_hub").delete().eq("id", str(suggestion_id)).execute()
        return
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )
