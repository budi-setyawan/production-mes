from __future__ import annotations

from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import AuditMixin, Base, Id


class Product(AuditMixin, Base):
    __tablename__ = "products"

    id: Mapped[Id]
    product_code: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    product_name: Mapped[str] = mapped_column(String(150))
    customer: Mapped[str] = mapped_column(String(150), default="")
    fiber_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    specification: Mapped[str] = mapped_column(Text, default="")
    bom: Mapped[BillOfMaterial | None] = relationship(back_populates="product", uselist=False, cascade="all, delete-orphan")
    work_orders: Mapped[list["WorkOrder"]] = relationship(back_populates="product")


class BillOfMaterial(AuditMixin, Base):
    __tablename__ = "bills_of_material"

    id: Mapped[Id]
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), unique=True)
    version: Mapped[str] = mapped_column(String(30), default="1.0")
    status: Mapped[str] = mapped_column(String(30), default="ACTIVE")
    product: Mapped[Product] = relationship(back_populates="bom")
    items: Mapped[list[BomItem]] = relationship(back_populates="bom", cascade="all, delete-orphan")


class BomItem(AuditMixin, Base):
    __tablename__ = "bom_items"

    id: Mapped[Id]
    bom_id: Mapped[int] = mapped_column(ForeignKey("bills_of_material.id"), index=True)
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id"))
    quantity_per_unit: Mapped[float] = mapped_column(Float)
    scrap_rate: Mapped[float] = mapped_column(Float, default=0)
    bom: Mapped[BillOfMaterial] = relationship(back_populates="items")
    material: Mapped["Material"] = relationship()


class Routing(AuditMixin, Base):
    __tablename__ = "routings"

    id: Mapped[Id]
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    process_code: Mapped[str] = mapped_column(String(50))
    sequence: Mapped[int] = mapped_column(Integer)
    description: Mapped[str] = mapped_column(Text, default="")
    product: Mapped[Product] = relationship()
