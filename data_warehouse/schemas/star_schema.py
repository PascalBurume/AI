"""
Star schema implementation for the data warehouse.
"""
from typing import List, Dict, Any
from sqlalchemy import create_engine, MetaData, inspect
from sqlalchemy.orm import sessionmaker
from ..models import Base
from ..models.dimensions import (
    DateDimension, CustomerDimension, ProductDimension,
    LocationDimension, TimeDimension
)
from ..models.facts import SalesFact, InventoryFact, CustomerActivityFact


class StarSchema:
    """Star schema manager for the data warehouse."""

    def __init__(self, database_url: str):
        """Initialize star schema with database connection."""
        self.engine = create_engine(database_url)
        self.Session = sessionmaker(bind=self.engine)
        self.metadata = MetaData()

        # Define schema structure
        self.dimensions = {
            'date': DateDimension,
            'customer': CustomerDimension,
            'product': ProductDimension,
            'location': LocationDimension,
            'time': TimeDimension,
        }

        self.facts = {
            'sales': SalesFact,
            'inventory': InventoryFact,
            'customer_activity': CustomerActivityFact,
        }

    def create_schema(self):
        """Create all dimension and fact tables."""
        Base.metadata.create_all(self.engine)
        print("Star schema created successfully!")

    def drop_schema(self):
        """Drop all tables (use with caution!)."""
        Base.metadata.drop_all(self.engine)
        print("Star schema dropped!")

    def get_schema_info(self) -> Dict[str, Any]:
        """Get information about the schema structure."""
        inspector = inspect(self.engine)
        tables = inspector.get_table_names()

        schema_info = {
            'dimensions': {},
            'facts': {},
            'total_tables': len(tables)
        }

        for table_name in tables:
            columns = inspector.get_columns(table_name)
            if table_name.startswith('dim_'):
                schema_info['dimensions'][table_name] = {
                    'columns': [col['name'] for col in columns],
                    'column_count': len(columns)
                }
            elif table_name.startswith('fact_'):
                schema_info['facts'][table_name] = {
                    'columns': [col['name'] for col in columns],
                    'column_count': len(columns)
                }

        return schema_info

    def validate_schema(self) -> Dict[str, bool]:
        """Validate that all expected tables exist."""
        inspector = inspect(self.engine)
        existing_tables = set(inspector.get_table_names())

        validation = {
            'dimensions': {},
            'facts': {},
            'is_valid': True
        }

        # Check dimensions
        for dim_name, dim_class in self.dimensions.items():
            table_name = dim_class.__tablename__
            exists = table_name in existing_tables
            validation['dimensions'][dim_name] = exists
            if not exists:
                validation['is_valid'] = False

        # Check facts
        for fact_name, fact_class in self.facts.items():
            table_name = fact_class.__tablename__
            exists = table_name in existing_tables
            validation['facts'][fact_name] = exists
            if not exists:
                validation['is_valid'] = False

        return validation

    def get_dimension_data(self, dimension_name: str, limit: int = 100) -> List[Dict]:
        """Retrieve data from a dimension table."""
        if dimension_name not in self.dimensions:
            raise ValueError(f"Unknown dimension: {dimension_name}")

        dim_class = self.dimensions[dimension_name]
        with self.Session() as session:
            results = session.query(dim_class).limit(limit).all()
            return [self._row_to_dict(row) for row in results]

    def get_fact_data(self, fact_name: str, limit: int = 100) -> List[Dict]:
        """Retrieve data from a fact table."""
        if fact_name not in self.facts:
            raise ValueError(f"Unknown fact: {fact_name}")

        fact_class = self.facts[fact_name]
        with self.Session() as session:
            results = session.query(fact_class).limit(limit).all()
            return [self._row_to_dict(row) for row in results]

    @staticmethod
    def _row_to_dict(row) -> Dict:
        """Convert SQLAlchemy row to dictionary."""
        return {c.name: getattr(row, c.name) for c in row.__table__.columns}
