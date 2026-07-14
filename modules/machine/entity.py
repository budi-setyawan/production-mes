from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import AuditMixin, Base, Id

if TYPE_CHECKING:
    from modules.production.entity import ProductionRun


class Machine(AuditMixin, Base):
    __tablename__ = "machines"

    id: Mapped[Id]
    machine_code: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    machine_name: Mapped[str] = mapped_column(String(150))
    machine_type: Mapped[str] = mapped_column(String(80), default="")
    status: Mapped[str] = mapped_column(String(30), default="ACTIVE", index=True)
    location: Mapped[str] = mapped_column(String(150), default="")
    description: Mapped[str] = mapped_column(Text, default="")

    parameter_definitions: Mapped[list[ParameterDefinition]] = relationship(
        back_populates="machine", cascade="all, delete-orphan"
    )
    production_runs: Mapped[list[ProductionRun]] = relationship(back_populates="machine")

    def __repr__(self) -> str:
        return f"Machine(code={self.machine_code!r})"


class ParameterDefinition(AuditMixin, Base):
    __tablename__ = "parameter_definitions"

    id: Mapped[Id]
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"), index=True)
    name: Mapped[str] = mapped_column(String(100))
    unit: Mapped[str] = mapped_column(String(30), default="")
    minimum: Mapped[float | None] = mapped_column(Float, nullable=True)
    maximum: Mapped[float | None] = mapped_column(Float, nullable=True)
    default_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    required: Mapped[bool] = mapped_column(Boolean, default=False)

    machine: Mapped[Machine] = relationship(back_populates="parameter_definitions")
