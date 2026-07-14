from __future__ import annotations

from datetime import date

from sqlalchemy import Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import AuditMixin, Base, Id


class WorkOrder(AuditMixin, Base):
    __tablename__ = "work_orders"

    id: Mapped[Id]
    work_order_number: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    target_length: Mapped[float | None] = mapped_column(Float, nullable=True)
    target_quantity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    priority: Mapped[str] = mapped_column(String(20), default="NORMAL")
    status: Mapped[str] = mapped_column(String(30), default="PLANNED", index=True)
    product: Mapped["Product"] = relationship(back_populates="work_orders")
    production_runs: Mapped[list["ProductionRun"]] = relationship(back_populates="work_order")
