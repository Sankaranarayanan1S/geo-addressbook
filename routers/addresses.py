import logging

from fastapi import APIRouter, Depends, HTTPException

from db import get_db
from schemas.address import (
    AddressBase,
    AddressResponse,
    AddressUpdate,
    AddressWithDistanceResponse,
    NearbyQueryParams,
)
from services.address import AddressService

logger = logging.getLogger(__name__)
router = APIRouter(tags=["addresses"])


def get_svc(db=Depends(get_db)) -> AddressService:
    return AddressService(db)


@router.post("/", response_model=AddressResponse, status_code=201, summary="Create one")
def create_address(body: AddressBase, svc: AddressService = Depends(get_svc)):
    addr = svc.create(body)
    return AddressResponse.model_validate(addr)


@router.get(
    "/",
    response_model=list[AddressResponse] | list[AddressWithDistanceResponse],
    summary="List all or nearby",
)
def list_addresses(
    svc: AddressService = Depends(get_svc),
    latitude: float | None = None,
    longitude: float | None = None,
    distance_km: float | None = None,
):
    if (latitude is not None or longitude is not None or distance_km is not None) and (
        latitude is None or longitude is None or distance_km is None
    ):
        raise HTTPException(
            status_code=422,
            detail="For nearby query provide all of: latitude, longitude, distance_km",
        )
    if latitude is not None and longitude is not None and distance_km is not None:
        NearbyQueryParams(
            latitude=latitude, longitude=longitude, distance_km=distance_km
        )
        pairs = svc.list_nearby(latitude, longitude, distance_km)
        return [
            AddressWithDistanceResponse(
                id=a.id,
                label=a.label,
                latitude=a.latitude,
                longitude=a.longitude,
                distance_km=km,
            )
            for a, km in pairs
        ]
    addrs = svc.list_all()
    return [AddressResponse.model_validate(a) for a in addrs]


@router.get("/{address_id}", response_model=AddressResponse, summary="Get one")
def get_address(address_id: int, svc: AddressService = Depends(get_svc)):
    addr = svc.get_by_id(address_id)
    if addr is None:
        logger.warning("Address not found id=%s", address_id)
        raise HTTPException(status_code=404, detail="Address not found")
    return AddressResponse.model_validate(addr)


@router.patch("/{address_id}", response_model=AddressResponse, summary="Update one")
def update_address(
    address_id: int, body: AddressUpdate, svc: AddressService = Depends(get_svc)
):
    addr = svc.update(address_id, body)
    if addr is None:
        logger.warning("Address not found id=%s", address_id)
        raise HTTPException(status_code=404, detail="Address not found")
    return AddressResponse.model_validate(addr)


@router.delete("/{address_id}", status_code=204, summary="Delete one")
def delete_address(address_id: int, svc: AddressService = Depends(get_svc)):
    if not svc.delete(address_id):
        logger.warning("Address not found id=%s", address_id)
        raise HTTPException(status_code=404, detail="Address not found")
