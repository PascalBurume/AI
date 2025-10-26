"""
Fact table models for the data warehouse.
"""
from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey
from .base import FactBase


class SalesFact(FactBase):
    """Sales fact table - stores transactional sales data."""
    __tablename__ = 'fact_sales'

    # Foreign keys to dimensions
    date_key = Column(Integer, ForeignKey('dim_date.id'))
    customer_key = Column(Integer, ForeignKey('dim_customer.id'))
    product_key = Column(Integer, ForeignKey('dim_product.id'))
    location_key = Column(Integer, ForeignKey('dim_location.id'))
    time_key = Column(Integer, ForeignKey('dim_time.id'))

    # Measures
    quantity = Column(Integer)
    unit_price = Column(Float)
    discount = Column(Float, default=0.0)
    tax = Column(Float, default=0.0)
    total_amount = Column(Float)
    profit = Column(Float)
    cost = Column(Float)

    # Degenerate dimensions
    transaction_id = Column(String(100), unique=True)
    order_id = Column(String(100))


class InventoryFact(FactBase):
    """Inventory fact table - stores inventory snapshots."""
    __tablename__ = 'fact_inventory'

    # Foreign keys to dimensions
    date_key = Column(Integer, ForeignKey('dim_date.id'))
    product_key = Column(Integer, ForeignKey('dim_product.id'))
    location_key = Column(Integer, ForeignKey('dim_location.id'))

    # Measures
    quantity_on_hand = Column(Integer)
    quantity_allocated = Column(Integer)
    quantity_available = Column(Integer)
    reorder_point = Column(Integer)
    safety_stock = Column(Integer)
    inventory_value = Column(Float)


class CustomerActivityFact(FactBase):
    """Customer activity fact table - stores customer interaction data."""
    __tablename__ = 'fact_customer_activity'

    # Foreign keys to dimensions
    date_key = Column(Integer, ForeignKey('dim_date.id'))
    customer_key = Column(Integer, ForeignKey('dim_customer.id'))
    time_key = Column(Integer, ForeignKey('dim_time.id'))

    # Measures
    page_views = Column(Integer, default=0)
    session_duration = Column(Float)  # in seconds
    items_viewed = Column(Integer, default=0)
    items_added_to_cart = Column(Integer, default=0)
    searches_performed = Column(Integer, default=0)

    # Degenerate dimensions
    session_id = Column(String(100))
    activity_type = Column(String(50))
