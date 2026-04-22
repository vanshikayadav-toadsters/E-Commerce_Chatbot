from uuid import UUID

from pydantic import BaseModel, Field


class AddressCreate(BaseModel):
    line1: str = Field(..., max_length=255)
    line2: str | None = Field(None, max_length=255)
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    pincode: str = Field(..., max_length=10)
    country: str = Field(default="India", max_length=60)
    is_default: bool = False


class AddressUpdate(BaseModel):
    line1: str | None = Field(None, max_length=255)
    line2: str | None = Field(None, max_length=255)
    city: str | None = Field(None, max_length=100)
    state: str | None = Field(None, max_length=100)
    pincode: str | None = Field(None, max_length=10)
    country: str | None = Field(None, max_length=60)
    is_default: bool | None = None


class AddressRead(BaseModel):
    id: UUID
    line1: str
    line2: str | None
    city: str
    state: str
    pincode: str
    country: str
    is_default: bool

    model_config = {"from_attributes": True}
