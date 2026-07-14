from sqlalchemy import select
from sqlalchemy.orm import Session

from modules.quality.entity import InspectionDefinition


class QualityRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_definition_by_code(self, code: str) -> InspectionDefinition | None:
        return self.session.scalar(select(InspectionDefinition).where(InspectionDefinition.inspection_code == code))

    def add_definition(self, definition: InspectionDefinition) -> InspectionDefinition:
        self.session.add(definition)
        self.session.flush()
        return definition

    def list_definitions(self) -> list[InspectionDefinition]:
        return list(self.session.scalars(select(InspectionDefinition).order_by(InspectionDefinition.inspection_code)))
