"""SQLAlchemy setup and application database lifecycle."""

from collections.abc import Generator
from datetime import datetime
from typing import Annotated

from sqlalchemy import DateTime, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


class Base(DeclarativeBase):
    """Base class shared by every persistence model."""


class AuditMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, nullable=False
    )
    created_by: Mapped[str | None] = mapped_column(nullable=True)
    updated_by: Mapped[str | None] = mapped_column(nullable=True)


Id = Annotated[int, mapped_column(primary_key=True)]


def make_engine(database_url: str = "sqlite:///production_mes.db"):
    return create_engine(database_url, connect_args={"check_same_thread": False} if database_url.startswith("sqlite") else {})


engine = make_engine()
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def init_database() -> None:
    """Import all models before creating tables so metadata is complete."""
    import modules.material.entity  # noqa: F401
    import modules.machine.entity  # noqa: F401
    import modules.operator.entity  # noqa: F401
    import modules.product.entity  # noqa: F401
    import modules.production.entity  # noqa: F401
    import modules.quality.entity  # noqa: F401
    import modules.work_order.entity  # noqa: F401

    Base.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
