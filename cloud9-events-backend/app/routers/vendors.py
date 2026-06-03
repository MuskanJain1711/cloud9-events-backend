from fastapi import APIRouter, Depends, HTTPException, status, Query
from supabase import Client
from uuid import UUID
from typing import List, Optional
from decimal import Decimal

from app.supabase_client import get_supabase
from app.schemas.vendor import VendorCreate, VendorResponse, VendorUpdate

router = APIRouter(prefix="/vendors", tags=["Vendors"])

@router.post("", response_model=VendorResponse, status_code=status.HTTP_201_CREATED)
def create_vendor(vendor: VendorCreate, db: Client = Depends(get_supabase)):
    try:
        response = db.table("vendors").insert({
            "vendor_name": vendor.vendor_name,
            "service_type": vendor.service_type,
            "contact": vendor.contact,
            "location": vendor.location,
            "price_range": float(vendor.price_range),
            "rating_summary": vendor.rating_summary,
            "cover_image": vendor.cover_image
        }).execute()

        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create vendor"
            )
        return response.data[0]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.get("", response_model=List[VendorResponse])
def list_vendors(
    service_type: Optional[str] = Query(None, description="Filter by service type"),
    location: Optional[str] = Query(None, description="Filter by location"),
    max_price: Optional[Decimal] = Query(None, description="Filter by maximum price range"),
    db: Client = Depends(get_supabase)
):
    try:
        query = db.table("vendors").select("*")
        if service_type:
            query = query.ilike("service_type", f"%{service_type}%")
        if location:
            query = query.ilike("location", f"%{location}%")
        
        response = query.execute()
        
        data = response.data
        if max_price is not None:
            data = [v for v in data if Decimal(str(v["price_range"])) <= max_price]
            
        return data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.get("/{vendor_id}", response_model=VendorResponse)
def get_vendor(vendor_id: UUID, db: Client = Depends(get_supabase)):
    try:
        response = db.table("vendors").select("*").eq("vendor_id", str(vendor_id)).execute()
        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vendor not found"
            )
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.put("/{vendor_id}", response_model=VendorResponse)
def update_vendor(vendor_id: UUID, vendor_update: VendorUpdate, db: Client = Depends(get_supabase)):
    try:
        existing = db.table("vendors").select("*").eq("vendor_id", str(vendor_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vendor not found"
            )

        update_data = {k: v for k, v in vendor_update.model_dump(exclude_unset=True).items() if v is not None}
        if "price_range" in update_data:
            update_data["price_range"] = float(update_data["price_range"])

        if not update_data:
            return existing.data[0]

        response = db.table("vendors").update(update_data).eq("vendor_id", str(vendor_id)).execute()
        return response.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.delete("/{vendor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vendor(vendor_id: UUID, db: Client = Depends(get_supabase)):
    try:
        existing = db.table("vendors").select("vendor_id").eq("vendor_id", str(vendor_id)).execute()
        if not existing.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vendor not found"
            )

        db.table("vendors").delete().eq("vendor_id", str(vendor_id)).execute()
        return
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )
