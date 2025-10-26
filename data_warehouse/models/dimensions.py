"""
Dimension table models for the data warehouse.
"""
from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean
from .base import DimensionBase


class DateDimension(DimensionBase):
    """Date dimension table."""
    __tablename__ = 'dim_date'

    date_key = Column(Integer, unique=True, nullable=False)
    full_date = Column(DateTime, nullable=False)
    day_of_week = Column(Integer)
    day_name = Column(String(10))
    day_of_month = Column(Integer)
    day_of_year = Column(Integer)
    week_of_year = Column(Integer)
    month = Column(Integer)
    month_name = Column(String(10))
    quarter = Column(Integer)
    year = Column(Integer)
    is_weekend = Column(Boolean)
    is_holiday = Column(Boolean, default=False)


class CustomerDimension(DimensionBase):
    """Customer dimension table."""
    __tablename__ = 'dim_customer'

    customer_key = Column(String(50), unique=True, nullable=False)
    customer_name = Column(String(200))
    email = Column(String(200))
    phone = Column(String(50))
    segment = Column(String(50))
    country = Column(String(100))
    state = Column(String(100))
    city = Column(String(100))
    postal_code = Column(String(20))
    registration_date = Column(DateTime)


class ProductDimension(DimensionBase):
    """Product dimension table."""
    __tablename__ = 'dim_product'

    product_key = Column(String(50), unique=True, nullable=False)
    product_name = Column(String(200))
    product_category = Column(String(100))
    product_subcategory = Column(String(100))
    brand = Column(String(100))
    supplier = Column(String(200))
    unit_cost = Column(Float)
    unit_price = Column(Float)


class LocationDimension(DimensionBase):
    """Location/Geography dimension table."""
    __tablename__ = 'dim_location'

    location_key = Column(String(50), unique=True, nullable=False)
    location_name = Column(String(200))
    address = Column(String(300))
    city = Column(String(100))
    state = Column(String(100))
    country = Column(String(100))
    postal_code = Column(String(20))
    region = Column(String(100))
    latitude = Column(Float)
    longitude = Column(Float)


class TimeDimension(DimensionBase):
    """Time dimension table."""
    __tablename__ = 'dim_time'

    time_key = Column(Integer, unique=True, nullable=False)
    hour = Column(Integer)
    minute = Column(Integer)
    second = Column(Integer)
    am_pm = Column(String(2))
    hour_12 = Column(Integer)
    time_of_day = Column(String(20))  # Morning, Afternoon, Evening, Night
