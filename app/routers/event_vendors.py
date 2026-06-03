from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client
from uuid import UUID
from typing import List

from app.supabase_client import get_supabase
from app.schemas.event_vendor import (
    EventVendorAssignmentCreate,
    EventVendorAssignmentResponse,
    EventVendorAssignmentUpdate
)

router = APIRouter(prefix="/events/{event_id}/vendors", tags=["Event Vendors"])

@router.post("", response_model=EventVendorAssignmentResponse, status_code=status.HTTP_201_CREATED)
def assign_vendor_to_event(event_id: UUID, assignment: EventVendorAssignmentCreate, db: Client = Depends(get_supabase)):
    try:
        # Check event existence
        event_check = db.table("events").select("event_id").eq("event_id", str(event_id)).execute()
        if not event_check.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )

        # Check vendor existence
        vendor_check = db.table("vendors").select("vendor_id").eq("vendor_id", str(assignment.vendor_id)).execute()
        if not vendor_check.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vendor not found"
            )

        # Check if already assigned
        existing = db.table("event_vendor_assignments")\
            .select("id")\
            .eq("event_id", str(event_id))\
            .eq("vendor_id", str(assignment.vendor_id))\
            .execute()
        if existing.data:
            # Update existing assignment
            response = db.table("event_vendor_assignments")\
                .update({
                    "ai_match_score": assignment.ai_match_score,
                    "is_selected": assignment.is_selected
                })\
                .eq("id", existing.data[0]["id"])\
                .execute()
        else:
            # Create new assignment
            response = db.table("event_vendor_assignments").insert({
                "event_id": str(event_id),
                "vendor_id": str(assignment.vendor_id),
                "ai_match_score": assignment.ai_match_score,
                "is_selected": assignment.is_selected
            }).execute()

        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create/update vendor assignment"
            )
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.get("", response_model=List[EventVendorAssignmentResponse])
def get_event_vendor_assignments(event_id: UUID, db: Client = Depends(get_supabase)):
    try:
        response = db.table("event_vendor_assignments").select("*").eq("event_id", str(event_id)).execute()
        return response.data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.put("/{assignment_id}", response_model=EventVendorAssignmentResponse)
def update_event_vendor_assignment(
    event_id: UUID,
    assignment_id: UUID,
    assignment_update: EventVendorAssignmentUpdate,
    db: Client = Depends(get_supabase)
):
    try:
        existing = db.table("event_vendor_assignments").select("*").eq("id", str(assignment_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vendor assignment not found"
            )
        
        if existing.data[0]["event_id"] != str(event_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assignment does not belong to the specified event"
            )

        update_data = {k: v for k, v in assignment_update.model_dump(exclude_unset=True).items() if v is not None}
        if not update_data:
            return existing.data[0]

        response = db.table("event_vendor_assignments").update(update_data).eq("id", str(assignment_id)).execute()
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.delete("/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vendor_assignment(event_id: UUID, assignment_id: UUID, db: Client = Depends(get_supabase)):
    try:
        existing = db.table("event_vendor_assignments").select("*").eq("id", str(assignment_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vendor assignment not found"
            )

        if existing.data[0]["event_id"] != str(event_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assignment does not belong to the specified event"
            )

        db.table("event_vendor_assignments").delete().eq("id", str(assignment_id)).execute()
        return
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )
