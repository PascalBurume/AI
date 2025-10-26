"""
Base extractor classes for ETL pipeline.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import pandas as pd
from loguru import logger


class BaseExtractor(ABC):
    """Abstract base class for data extractors."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize extractor with configuration."""
        self.config = config or {}
        self.logger = logger

    @abstractmethod
    def extract(self) -> pd.DataFrame:
        """Extract data from source. Must be implemented by subclasses."""
        pass

    def validate_extraction(self, df: pd.DataFrame) -> bool:
        """Validate extracted data."""
        if df is None or df.empty:
            self.logger.warning("Extracted data is empty")
            return False
        self.logger.info(f"Extracted {len(df)} rows")
        return True


class CSVExtractor(BaseExtractor):
    """Extract data from CSV files."""

    def extract(self) -> pd.DataFrame:
        """Extract data from CSV file."""
        file_path = self.config.get('file_path')
        if not file_path:
            raise ValueError("file_path is required in config")

        self.logger.info(f"Extracting data from {file_path}")
        df = pd.read_csv(file_path, **self.config.get('read_options', {}))
        self.validate_extraction(df)
        return df


class DatabaseExtractor(BaseExtractor):
    """Extract data from database using SQL queries."""

    def extract(self) -> pd.DataFrame:
        """Extract data using SQL query."""
        from sqlalchemy import create_engine

        connection_string = self.config.get('connection_string')
        query = self.config.get('query')

        if not connection_string or not query:
            raise ValueError("connection_string and query are required")

        self.logger.info(f"Extracting data from database")
        engine = create_engine(connection_string)
        df = pd.read_sql(query, engine)
        self.validate_extraction(df)
        return df


class APIExtractor(BaseExtractor):
    """Extract data from REST APIs."""

    def extract(self) -> pd.DataFrame:
        """Extract data from API endpoint."""
        import requests

        url = self.config.get('url')
        headers = self.config.get('headers', {})
        params = self.config.get('params', {})

        if not url:
            raise ValueError("url is required in config")

        self.logger.info(f"Extracting data from API: {url}")
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()

        data = response.json()
        df = pd.DataFrame(data if isinstance(data, list) else [data])
        self.validate_extraction(df)
        return df
