from sqlalchemy import select
from sqlalchemy.orm import Session

from modules.material.entity import Material, MaterialLot


class MaterialRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_material_by_code(self, code: str) -> Material | None:
        return self.session.scalar(select(Material).where(Material.material_code == code))

    def get_lot_by_identifier(self, identifier: str) -> MaterialLot | None:
        return self.session.scalar(select(MaterialLot).where(MaterialLot.identifier == identifier))

    def get_lot(self, lot_id: int) -> MaterialLot | None:
        return self.session.get(MaterialLot, lot_id)

    def add(self, entity: Material | MaterialLot) -> Material | MaterialLot:
        self.session.add(entity)
        self.session.flush()
        return entity

    def available_lots(self) -> list[MaterialLot]:
        return list(self.session.scalars(
            select(MaterialLot).where(MaterialLot.status == 'AVAILABLE', MaterialLot.remaining_length > 0)
            .order_by(MaterialLot.lot_number)
        ))
