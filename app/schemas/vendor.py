from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional
from decimal import Decimal

class VendorBase(BaseModel):
    vendor_name: str = Field(..., examples=["Luxe Palate Catering", "The Glass Foundry"])
    service_type: str = Field(..., examples=["Catering", "Decor & AV Tech", "Entertainment", "Decor"])
    contact: Optional[str] = Field(None, examples=["+91-9876543210"])
    location: str = Field(..., examples=["Mumbai / Udaipur", "Jaipur / Udaipur"])
    price_range: Decimal = Field(..., ge=0, examples=[7500.00])
    
    # Upgraded columns
    rating_summary: str = Field(default="5.0 (100+ Reviews)", examples=["5.0 (150 Reviews)"])
    cover_image: Optional[str] = Field(None, examples=["https://images.unsplash.com/photo-1555244162-803834f70033"])

class VendorCreate(VendorBase):
    pass

class VendorUpdate(BaseModel):
    vendor_name: Optional[str] = None
    service_type: Optional[str] = None
    contact: Optional[str] = None
    location: Optional[str] = None
    price_range: Optional[Decimal] = None
    rating_summary: Optional[str] = None
    cover_image: Optional[str] = None

class VendorResponse(VendorBase):
    vendor_id: UUID

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "vendor_id": "c8806282-3714-4903-b053-de916cea8c72",
                "vendor_name": "Luxe Palate Catering",
                "service_type": "Catering",
                "contact": None,
                "location": "Mumbai / Udaipur",
                "price_range": "7500.00",
                "rating_summary": "5.0 (150 Reviews)",
                "cover_image": "https://images.unsplash.com/photo-1555244162-803834f70033"
            }
        }
