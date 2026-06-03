from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client
from uuid import UUID
from typing import List

from app.supabase_client import get_supabase
from app.schemas.user import UserCreate, UserResponse, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Client = Depends(get_supabase)):
    try:
        # Check if email already exists
        existing = db.table("users").select("user_id").eq("email", user.email).execute()
        if existing.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is already registered"
            )

        # Insert user
        response = db.table("users").insert({
            "name": user.name,
            "email": user.email,
            "role": user.role.value
        }).execute()

        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create user record"
            )
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: UUID, db: Client = Depends(get_supabase)):
    try:
        response = db.table("users").select("*").eq("user_id", str(user_id)).execute()
        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: UUID, user_update: UserUpdate, db: Client = Depends(get_supabase)):
    try:
        # Check if user exists
        existing = db.table("users").select("*").eq("user_id", str(user_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        update_data = {k: v for k, v in user_update.model_dump(exclude_unset=True).items() if v is not None}
        if "role" in update_data:
            update_data["role"] = update_data["role"].value

        if not update_data:
            return existing.data[0]

        # If updating email, check uniqueness
        if "email" in update_data and update_data["email"] != existing.data[0]["email"]:
            email_check = db.table("users").select("user_id").eq("email", update_data["email"]).execute()
            if email_check.data:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email is already in use by another user"
                )

        response = db.table("users").update(update_data).eq("user_id", str(user_id)).execute()
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )
