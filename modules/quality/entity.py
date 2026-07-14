"""Quality bounded-context entities.

Inspection records remain children of ``ProductionRun`` because they are part
of the execution aggregate. This module owns reusable inspection definitions.
"""

from sqlalchemy import Boolean, Float, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from database import AuditMixin, Base, Id
from modules.production.entity import Inspection as InspectionRecord


class InspectionDefinition(AuditMixin, Base):
    __tablename__ = 'inspection_definitions'

    id: Mapped[Id]
    inspection_code: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    inspection_name: Mapped[str] = mapped_column(String(150))
    category: Mapped[str] = mapped_column(String(80), default='')
    unit: Mapped[str] = mapped_column(String(30), default='')
    minimum: Mapped[float | None] = mapped_column(Float, nullable=True)
    maximum: Mapped[float | None] = mapped_column(Float, nullable=True)
    required: Mapped[bool] = mapped_column(Boolean, default=True)
    instruction: Mapped[str] = mapped_column(Text, default='')
    status: Mapped[str] = mapped_column(String(30), default='ACTIVE', index=True)


__all__ = ['InspectionDefinition', 'InspectionRecord']
