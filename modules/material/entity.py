from __future__ import annotations

from sqlalchemy import Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import AuditMixin, Base, Id


class Material(AuditMixin, Base):
    __tablename__ = "materials"

    id: Mapped[Id]
    material_code: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    material_name: Mapped[str] = mapped_column(String(150))
    category: Mapped[str] = mapped_column(String(80), default="")
    unit: Mapped[str] = mapped_column(String(20), default="M")
    specification: Mapped[str] = mapped_column(Text, default="")
    lots: Mapped[list[MaterialLot]] = relationship(back_populates="material", cascade="all, delete-orphan")


class MaterialLot(AuditMixin, Base):
    __tablename__ = "material_lots"

    id: Mapped[Id]
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id"), index=True)
    lot_number: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    reel_number: Mapped[str] = mapped_column(String(80), default="")
    identifier: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    remaining_length: Mapped[float] = mapped_column(Float, default=0)
    reserved_length: Mapped[float] = mapped_column(Float, default=0)
    status: Mapped[str] = mapped_column(String(30), default="AVAILABLE", index=True)
    material: Mapped[Material] = relationship(back_populates="lots")
    usages: Mapped[list["MaterialUsage"]] = relationship(back_populates="material_lot")
