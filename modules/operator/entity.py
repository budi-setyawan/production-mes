from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import AuditMixin, Base, Id


class Operator(AuditMixin, Base):
    __tablename__ = "operators"

    id: Mapped[Id]
    operator_code: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    operator_name: Mapped[str] = mapped_column(String(150))
    department: Mapped[str] = mapped_column(String(100), default="")
    status: Mapped[str] = mapped_column(String(30), default="ACTIVE")
    production_runs: Mapped[list["ProductionRun"]] = relationship(back_populates="operator")
