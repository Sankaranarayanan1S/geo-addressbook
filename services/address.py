import logging

from geopy.distance import geodesic
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.address import Address
from schemas.address import AddressBase, AddressUpdate

logger = logging.getLogger(__name__)


class AddressService:
    def __init__(self, session: Session):
        self._session = session

    def create(self, data: AddressBase) -> Address:
        addr = Address(label=data.label, latitude=data.latitude, longitude=data.longitude)
        self._session.add(addr)
        self._session.flush()
        self._session.refresh(addr)
        logger.info("Address created id=%s", addr.id)
        return addr

    def get_by_id(self, address_id: int) -> Address | None:
        return self._session.get(Address, address_id)

    def list_all(self) -> list[Address]:
        stmt = select(Address).order_by(Address.id)
        return list(self._session.scalars(stmt).all())

    def update(self, address_id: int, data: AddressUpdate) -> Address | None:
        addr = self.get_by_id(address_id)
        if addr is None:
            return None
        if data.label is not None:
            addr.label = data.label
        if data.latitude is not None:
            addr.latitude = data.latitude
        if data.longitude is not None:
            addr.longitude = data.longitude
        self._session.flush()
        self._session.refresh(addr)
        logger.info("Address updated id=%s", address_id)
        return addr

    def delete(self, address_id: int) -> bool:
        addr = self.get_by_id(address_id)
        if addr is None:
            return False
        self._session.delete(addr)
        logger.info("Address deleted id=%s", address_id)
        return True

    def list_nearby(self, latitude: float, longitude: float, distance_km: float) -> list[tuple[Address, float]]:
        center = (latitude, longitude)
        results = []
        for addr in self.list_all():
            km = geodesic(center, (addr.latitude, addr.longitude)).kilometers
            if km <= distance_km:
                results.append((addr, km))
        results.sort(key=lambda x: x[1])
        logger.info("Nearby query (%s, %s) radius=%s km -> %s results", latitude, longitude, distance_km, len(results))
        return results
