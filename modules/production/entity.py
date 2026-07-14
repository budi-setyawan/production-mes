from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import AuditMixin, Base, Id


class ProductionRun(AuditMixin, Base):
    """Aggregate root for all production execution records."""

    __tablename__ = "production_runs"

    id: Mapped[Id]
    process_code: Mapped[str] = mapped_column(String(50), index=True)
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"), index=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("operators.id"), index=True)
    work_order_id: Mapped[int] = mapped_column(ForeignKey("work_orders.id"), index=True)
    start_time: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, index=True
    )
    end_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    shift: Mapped[str] = mapped_column(String(30), default="")
    status: Mapped[str] = mapped_column(String(30), default="STARTED", index=True)
    produced_length: Mapped[float] = mapped_column(Float, default=0)
    produced_quantity: Mapped[int] = mapped_column(Integer, default=0)

    machine: Mapped["Machine"] = relationship(back_populates="production_runs")
    operator: Mapped["Operator"] = relationship(back_populates="production_runs")
    work_order: Mapped["WorkOrder"] = relationship(back_populates="production_runs")
    material_usages: Mapped[list[MaterialUsage]] = relationship(
        back_populates="production_run", cascade="all, delete-orphan"
    )
    tool_usages: Mapped[list[ToolUsage]] = relationship(
        back_populates="production_run", cascade="all, delete-orphan"
    )
    parameter_values: Mapped[list[ParameterValue]] = relationship(
        back_populates="production_run", cascade="all, delete-orphan"
    )
    inspections: Mapped[list[Inspection]] = relationship(
        back_populates="production_run", cascade="all, delete-orphan"
    )
    abnormal_reports: Mapped[list[AbnormalReport]] = relationship(
        back_populates="production_run", cascade="all, delete-orphan"
    )
    attachments: Mapped[list[Attachment]] = relationship(
        back_populates="production_run", cascade="all, delete-orphan"
    )
    events: Mapped[list[ProductionEvent]] = relationship(
        back_populates="production_run", cascade="all, delete-orphan"
    )


class MaterialUsage(AuditMixin, Base):
    __tablename__ = "material_usages"

    id: Mapped[Id]
    production_run_id: Mapped[int] = mapped_column(
        ForeignKey("production_runs.id"), index=True
    )
    material_lot_id: Mapped[int] = mapped_column(
        ForeignKey("material_lots.id"), index=True
    )
    payoff_position: Mapped[str] = mapped_column(String(50), default="")
    used_length: Mapped[float] = mapped_column(Float)
    remaining_length: Mapped[float] = mapped_column(Float)
    production_run: Mapped[ProductionRun] = relationship(
        back_populates="material_usages"
    )
    material_lot: Mapped["MaterialLot"] = relationship(back_populates="usages")


class Tool(AuditMixin, Base):
    __tablename__ = "tools"

    id: Mapped[Id]
    tool_number: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    tool_type: Mapped[str] = mapped_column(String(80))
    size: Mapped[str] = mapped_column(String(50), default="")
    status: Mapped[str] = mapped_column(String(30), default="AVAILABLE")
    usages: Mapped[list[ToolUsage]] = relationship(back_populates="tool")


class ToolUsage(AuditMixin, Base):
    __tablename__ = "tool_usages"

    id: Mapped[Id]
    production_run_id: Mapped[int] = mapped_column(
        ForeignKey("production_runs.id"), index=True
    )
    tool_id: Mapped[int] = mapped_column(ForeignKey("tools.id"), index=True)
    install_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    remove_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    production_run: Mapped[ProductionRun] = relationship(back_populates="tool_usages")
    tool: Mapped[Tool] = relationship(back_populates="usages")


class ParameterValue(AuditMixin, Base):
    __tablename__ = "parameter_values"

    id: Mapped[Id]
    production_run_id: Mapped[int] = mapped_column(
        ForeignKey("production_runs.id"), index=True
    )
    parameter_definition_id: Mapped[int | None] = mapped_column(
        ForeignKey("parameter_definitions.id"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(100))
    unit: Mapped[str] = mapped_column(String(30), default="")
    value: Mapped[float] = mapped_column(Float)
    production_run: Mapped[ProductionRun] = relationship(
        back_populates="parameter_values"
    )


class Inspection(AuditMixin, Base):
    __tablename__ = "inspections"

    id: Mapped[Id]
    production_run_id: Mapped[int] = mapped_column(
        ForeignKey("production_runs.id"), index=True
    )
    inspection_item: Mapped[str] = mapped_column(String(150))
    result: Mapped[str] = mapped_column(String(10))  # PASS, FAIL, N/A
    measured_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    remark: Mapped[str] = mapped_column(Text, default="")
    production_run: Mapped[ProductionRun] = relationship(back_populates="inspections")


class AbnormalReport(AuditMixin, Base):
    __tablename__ = "abnormal_reports"

    id: Mapped[Id]
    production_run_id: Mapped[int] = mapped_column(
        ForeignKey("production_runs.id"), index=True
    )
    report_number: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    severity: Mapped[str] = mapped_column(String(20))
    description: Mapped[str] = mapped_column(Text)
    countermeasure: Mapped[str] = mapped_column(Text, default="")
    production_run: Mapped[ProductionRun] = relationship(
        back_populates="abnormal_reports"
    )


class Attachment(AuditMixin, Base):
    __tablename__ = "attachments"

    id: Mapped[Id]
    production_run_id: Mapped[int] = mapped_column(
        ForeignKey("production_runs.id"), index=True
    )
    file_name: Mapped[str] = mapped_column(String(255))
    file_path: Mapped[str] = mapped_column(String(500))
    media_type: Mapped[str] = mapped_column(String(100), default="")
    production_run: Mapped[ProductionRun] = relationship(back_populates="attachments")


class ProductionEvent(AuditMixin, Base):
    __tablename__ = "production_events"

    id: Mapped[Id]
    production_run_id: Mapped[int] = mapped_column(
        ForeignKey("production_runs.id"), index=True
    )
    event_type: Mapped[str] = mapped_column(
        String(30), index=True
    )  # START/STOP/BREAK/PARAMETER_CHANGE/MATERIAL_CHANGE/RESUME/FINISH
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, index=True
    )
    description: Mapped[str] = mapped_column(Text, default="")
    production_run: Mapped[ProductionRun] = relationship(back_populates="events")
