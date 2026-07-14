"""Compatibility exports for machine ORM models."""

from database import Base
from modules.machine.entity import Machine, ParameterDefinition

__all__ = ["Base", "Machine", "ParameterDefinition"]
