"""
Base transformer classes for ETL pipeline.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Callable
import pandas as pd
from loguru import logger


class BaseTransformer(ABC):
    """Abstract base class for data transformers."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize transformer with configuration."""
        self.config = config or {}
        self.logger = logger

    @abstractmethod
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Transform data. Must be implemented by subclasses."""
        pass


class DataCleaningTransformer(BaseTransformer):
    """Clean and standardize data."""

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply data cleaning transformations."""
        self.logger.info("Applying data cleaning transformations")

        # Remove duplicates
        if self.config.get('remove_duplicates', True):
            initial_count = len(df)
            df = df.drop_duplicates()
            self.logger.info(f"Removed {initial_count - len(df)} duplicate rows")

        # Handle missing values
        if 'fill_na' in self.config:
            df = df.fillna(self.config['fill_na'])

        # Drop rows with missing values in specific columns
        if 'dropna_columns' in self.config:
            df = df.dropna(subset=self.config['dropna_columns'])

        # Strip whitespace from string columns
        string_columns = df.select_dtypes(include=['object']).columns
        df[string_columns] = df[string_columns].apply(lambda x: x.str.strip() if x.dtype == "object" else x)

        return df


class DimensionTransformer(BaseTransformer):
    """Transform data for dimension tables."""

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Transform data to dimension table format."""
        self.logger.info("Transforming data for dimension table")

        # Select and rename columns
        if 'column_mapping' in self.config:
            df = df.rename(columns=self.config['column_mapping'])

        # Add surrogate key if needed
        if self.config.get('add_surrogate_key', False):
            df.insert(0, 'id', range(1, len(df) + 1))

        # Add timestamp columns
        if self.config.get('add_timestamps', True):
            df['created_at'] = pd.Timestamp.now()
            df['updated_at'] = pd.Timestamp.now()

        return df


class FactTransformer(BaseTransformer):
    """Transform data for fact tables."""

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Transform data to fact table format."""
        self.logger.info("Transforming data for fact table")

        # Calculate derived measures
        if 'calculated_fields' in self.config:
            for field_name, calculation in self.config['calculated_fields'].items():
                df[field_name] = df.eval(calculation)

        # Convert foreign keys
        if 'dimension_mappings' in self.config:
            for dim_name, mapping in self.config['dimension_mappings'].items():
                # This would typically involve lookups to dimension tables
                # Simplified for this example
                pass

        # Ensure numeric types for measures
        if 'measure_columns' in self.config:
            for col in self.config['measure_columns']:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')

        return df


class AggregationTransformer(BaseTransformer):
    """Aggregate data at different grain levels."""

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply aggregation transformations."""
        self.logger.info("Applying aggregation transformations")

        group_by = self.config.get('group_by', [])
        aggregations = self.config.get('aggregations', {})

        if not group_by or not aggregations:
            self.logger.warning("No group_by or aggregations specified")
            return df

        df_agg = df.groupby(group_by).agg(aggregations).reset_index()
        self.logger.info(f"Aggregated from {len(df)} to {len(df_agg)} rows")

        return df_agg
