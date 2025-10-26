"""
Base loader classes for ETL pipeline.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import pandas as pd
from loguru import logger
from sqlalchemy import create_engine


class BaseLoader(ABC):
    """Abstract base class for data loaders."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize loader with configuration."""
        self.config = config or {}
        self.logger = logger

    @abstractmethod
    def load(self, df: pd.DataFrame) -> None:
        """Load data to destination. Must be implemented by subclasses."""
        pass


class DatabaseLoader(BaseLoader):
    """Load data to database tables."""

    def load(self, df: pd.DataFrame) -> None:
        """Load DataFrame to database table."""
        connection_string = self.config.get('connection_string')
        table_name = self.config.get('table_name')
        if_exists = self.config.get('if_exists', 'append')

        if not connection_string or not table_name:
            raise ValueError("connection_string and table_name are required")

        self.logger.info(f"Loading {len(df)} rows to {table_name}")

        engine = create_engine(connection_string)
        df.to_sql(
            name=table_name,
            con=engine,
            if_exists=if_exists,
            index=False,
            chunksize=self.config.get('chunksize', 1000)
        )

        self.logger.info(f"Successfully loaded data to {table_name}")


class CSVLoader(BaseLoader):
    """Load data to CSV files."""

    def load(self, df: pd.DataFrame) -> None:
        """Load DataFrame to CSV file."""
        file_path = self.config.get('file_path')
        if not file_path:
            raise ValueError("file_path is required in config")

        self.logger.info(f"Loading {len(df)} rows to {file_path}")
        df.to_csv(file_path, index=False, **self.config.get('write_options', {}))
        self.logger.info(f"Successfully loaded data to {file_path}")


class IncrementalLoader(BaseLoader):
    """Load data incrementally with change detection."""

    def load(self, df: pd.DataFrame) -> None:
        """Load data incrementally to database."""
        connection_string = self.config.get('connection_string')
        table_name = self.config.get('table_name')
        key_columns = self.config.get('key_columns', [])

        if not all([connection_string, table_name, key_columns]):
            raise ValueError("connection_string, table_name, and key_columns are required")

        self.logger.info(f"Loading {len(df)} rows incrementally to {table_name}")

        engine = create_engine(connection_string)

        # Read existing data
        try:
            existing_df = pd.read_sql(f"SELECT * FROM {table_name}", engine)
        except Exception:
            # Table doesn't exist, do full load
            self.logger.info("Table doesn't exist, performing full load")
            df.to_sql(table_name, engine, if_exists='replace', index=False)
            return

        # Identify new and changed records
        merged = df.merge(
            existing_df,
            on=key_columns,
            how='left',
            indicator=True,
            suffixes=('', '_existing')
        )

        new_records = merged[merged['_merge'] == 'left_only']
        self.logger.info(f"Found {len(new_records)} new records")

        # Load new records
        if not new_records.empty:
            # Drop merge indicator and existing columns
            cols_to_keep = [col for col in new_records.columns
                          if not col.endswith('_existing') and col != '_merge']
            new_records[cols_to_keep].to_sql(
                table_name,
                engine,
                if_exists='append',
                index=False
            )

        self.logger.info("Incremental load completed")
