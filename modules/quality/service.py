from core.exceptions import DomainError
from modules.quality.entity import InspectionDefinition
from modules.quality.repository import QualityRepository


class QualityService:
    def __init__(self, repo: QualityRepository):
        self.repo = repo

    def create_definition(self, *, inspection_code: str, inspection_name: str, category: str = '', unit: str = '', minimum: float | None = None, maximum: float | None = None, required: bool = True, instruction: str = '') -> InspectionDefinition:
        code = inspection_code.strip().upper()
        if not code or not inspection_name.strip():
            raise DomainError('Inspection code and name are required.')
        if minimum is not None and maximum is not None and minimum > maximum:
            raise DomainError('Minimum cannot exceed maximum.')
        if self.repo.get_definition_by_code(code):
            raise DomainError(f"Inspection code '{code}' already exists.")
        return self.repo.add_definition(InspectionDefinition(inspection_code=code, inspection_name=inspection_name.strip(), category=category.strip(), unit=unit.strip(), minimum=minimum, maximum=maximum, required=required, instruction=instruction.strip()))
