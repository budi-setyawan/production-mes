from core.exceptions import DomainError
from modules.material.entity import Material, MaterialLot
from modules.material.repository import MaterialRepository


class MaterialService:
    def __init__(self, repo: MaterialRepository):
        self.repo = repo

    def create_material(self, *, material_code: str, material_name: str, category: str = '', unit: str = 'M', specification: str = '') -> Material:
        code = material_code.strip().upper()
        if not code or not material_name.strip():
            raise DomainError('Material code and name are required.')
        if self.repo.get_material_by_code(code):
            raise DomainError(f"Material code '{code}' already exists.")
        return self.repo.add(Material(material_code=code, material_name=material_name.strip(), category=category.strip(), unit=unit, specification=specification.strip()))  # type: ignore[return-value]

    def create_lot(self, *, material_id: int, lot_number: str, identifier: str, reel_number: str = '', remaining_length: float = 0) -> MaterialLot:
        if not lot_number.strip() or not identifier.strip():
            raise DomainError('Lot number and identifier are required.')
        if remaining_length < 0:
            raise DomainError('Remaining length cannot be negative.')
        if self.repo.get_lot_by_identifier(identifier.strip().upper()):
            raise DomainError(f"Lot identifier '{identifier}' already exists.")
        return self.repo.add(MaterialLot(material_id=material_id, lot_number=lot_number.strip().upper(), identifier=identifier.strip().upper(), reel_number=reel_number.strip(), remaining_length=remaining_length, status='AVAILABLE'))  # type: ignore[return-value]
