from pydantic import BaseModel, Field


class AddressBase(BaseModel):
    label: str = Field(..., min_length=1, max_length=255)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class AddressUpdate(BaseModel):
    label: str | None = Field(None, min_length=1, max_length=255)
    latitude: float | None = Field(None, ge=-90, le=90)
    longitude: float | None = Field(None, ge=-180, le=180)


class AddressResponse(AddressBase):
    id: int
    model_config = {"from_attributes": True}


class NearbyQueryParams(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    distance_km: float = Field(..., ge=0)


class AddressWithDistanceResponse(AddressResponse):
    distance_km: float
