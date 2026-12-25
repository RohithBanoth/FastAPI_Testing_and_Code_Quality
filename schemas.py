"""Pydantic schemas for product request validation and API responses."""

from pydantic import BaseModel, ConfigDict, Field


class ProductRequest(BaseModel):
    """Validate product name and price for creation and updates."""

    name: str = Field(min_length=1)
    price: int = Field(gt=0, le=9223372036854775807)


class ProductResponse(BaseModel):
    """Define the product details returned in API responses."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    price: int
