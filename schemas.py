from pydantic import BaseModel, ConfigDict, Field


class ProductRequest(BaseModel):
    name: str = Field(min_length=1)
    price: int = Field(gt=0, le=9223372036854775807)


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    price: int
