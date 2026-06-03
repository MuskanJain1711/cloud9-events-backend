from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client
from uuid import UUID
from typing import List

from app.supabase_client import get_supabase
from app.schemas.recommendation import RecommendationCreate, RecommendationResponse, RecommendationUpdate

router = APIRouter(prefix="/events/{event_id}/recommendations", tags=["Recommendations"])

@router.post("", response_model=RecommendationResponse, status_code=status.HTTP_201_CREATED)
def create_recommendation(event_id: UUID, rec: RecommendationCreate, db: Client = Depends(get_supabase)):
    try:
        # Verify event exists
        event_check = db.table("events").select("event_id").eq("event_id", str(event_id)).execute()
        if not event_check.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Event with ID {event_id} not found"
            )

        # Insert recommendation
        response = db.table("recommendations").insert({
            "event_id": str(event_id),
            "venue": rec.venue,
            "catering": rec.catering,
            "decoration_theme": rec.decoration_theme,
            "entertainment": rec.entertainment,
            "estimated_cost": float(rec.estimated_cost) if rec.estimated_cost is not None else None
        }).execute()

        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save recommendation"
            )
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.get("", response_model=List[RecommendationResponse])
def get_recommendations(event_id: UUID, db: Client = Depends(get_supabase)):
    try:
        # Verify event exists
        event_check = db.table("events").select("event_id").eq("event_id", str(event_id)).execute()
        if not event_check.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Event with ID {event_id} not found"
            )

        response = db.table("recommendations").select("*").eq("event_id", str(event_id)).execute()
        return response.data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.put("/{recommendation_id}", response_model=RecommendationResponse)
def update_recommendation(
    event_id: UUID,
    recommendation_id: UUID,
    rec_update: RecommendationUpdate,
    db: Client = Depends(get_supabase)
):
    try:
        # Check if recommendation exists and matches the event_id
        existing = db.table("recommendations").select("*").eq("recommendation_id", str(recommendation_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recommendation not found"
            )
        
        if existing.data[0]["event_id"] != str(event_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Recommendation does not belong to the specified event"
            )

        update_data = {k: v for k, v in rec_update.model_dump(exclude_unset=True).items() if v is not None}
        if "estimated_cost" in update_data and update_data["estimated_cost"] is not None:
            update_data["estimated_cost"] = float(update_data["estimated_cost"])

        if not update_data:
            return existing.data[0]

        response = db.table("recommendations").update(update_data).eq("recommendation_id", str(recommendation_id)).execute()
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.delete("/{recommendation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recommendation(event_id: UUID, recommendation_id: UUID, db: Client = Depends(get_supabase)):
    try:
        existing = db.table("recommendations").select("*").eq("recommendation_id", str(recommendation_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recommendation not found"
            )

        if existing.data[0]["event_id"] != str(event_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Recommendation does not belong to the specified event"
            )

        db.table("recommendations").delete().eq("recommendation_id", str(recommendation_id)).execute()
        return
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )
