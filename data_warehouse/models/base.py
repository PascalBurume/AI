"""
Base models for data warehouse entities.
"""
from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from pydantic import BaseModel

Base = declarative_base()


class DimensionBase(Base):
    """Base class for dimension tables."""
    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)


class FactBase(Base):
    """Base class for fact tables."""
    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class DimensionSchema(BaseModel):
    """Pydantic schema for dimension configuration."""
    name: str
    description: str
    attributes: Dict[str, str]
    slowly_changing_type: int = 1  # SCD Type 1, 2, or 3


class FactSchema(BaseModel):
    """Pydantic schema for fact table configuration."""
    name: str
    description: str
    measures: Dict[str, str]
    dimensions: list[str]
    grain: str
