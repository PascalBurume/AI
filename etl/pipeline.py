"""
ETL Pipeline orchestrator.
"""
from typing import List, Optional, Dict, Any
import pandas as pd
from loguru import logger
from .extractors.base_extractor import BaseExtractor
from .transformers.base_transformer import BaseTransformer
from .loaders.base_loader import BaseLoader


class ETLPipeline:
    """Orchestrates ETL pipeline execution."""

    def __init__(self, name: str):
        """Initialize ETL pipeline."""
        self.name = name
        self.extractors: List[BaseExtractor] = []
        self.transformers: List[BaseTransformer] = []
        self.loaders: List[BaseLoader] = []
        self.logger = logger

    def add_extractor(self, extractor: BaseExtractor) -> 'ETLPipeline':
        """Add an extractor to the pipeline."""
        self.extractors.append(extractor)
        return self

    def add_transformer(self, transformer: BaseTransformer) -> 'ETLPipeline':
        """Add a transformer to the pipeline."""
        self.transformers.append(transformer)
        return self

    def add_loader(self, loader: BaseLoader) -> 'ETLPipeline':
        """Add a loader to the pipeline."""
        self.loaders.append(loader)
        return self

    def execute(self) -> Dict[str, Any]:
        """Execute the complete ETL pipeline."""
        self.logger.info(f"Starting ETL pipeline: {self.name}")

        try:
            # Extract
            self.logger.info("Starting extraction phase")
            all_data = []
            for extractor in self.extractors:
                data = extractor.extract()
                all_data.append(data)

            # Combine all extracted data
            if len(all_data) == 0:
                raise ValueError("No data extracted")
            elif len(all_data) == 1:
                df = all_data[0]
            else:
                df = pd.concat(all_data, ignore_index=True)

            self.logger.info(f"Extraction complete: {len(df)} rows")

            # Transform
            self.logger.info("Starting transformation phase")
            for transformer in self.transformers:
                df = transformer.transform(df)
                self.logger.info(f"Applied {transformer.__class__.__name__}")

            self.logger.info(f"Transformation complete: {len(df)} rows")

            # Load
            self.logger.info("Starting load phase")
            for loader in self.loaders:
                loader.load(df)
                self.logger.info(f"Applied {loader.__class__.__name__}")

            self.logger.info(f"ETL pipeline {self.name} completed successfully")

            return {
                'status': 'success',
                'pipeline': self.name,
                'rows_processed': len(df),
                'extractors': len(self.extractors),
                'transformers': len(self.transformers),
                'loaders': len(self.loaders)
            }

        except Exception as e:
            self.logger.error(f"ETL pipeline {self.name} failed: {e}")
            return {
                'status': 'failed',
                'pipeline': self.name,
                'error': str(e)
            }


class PipelineBuilder:
    """Builder pattern for creating ETL pipelines."""

    @staticmethod
    def build_dimension_pipeline(
        dimension_name: str,
        source_config: Dict[str, Any],
        target_config: Dict[str, Any]
    ) -> ETLPipeline:
        """Build a pipeline for loading dimension tables."""
        from .extractors.base_extractor import CSVExtractor, DatabaseExtractor
        from .transformers.base_transformer import DataCleaningTransformer, DimensionTransformer
        from .loaders.base_loader import DatabaseLoader

        pipeline = ETLPipeline(f"dimension_{dimension_name}")

        # Add extractor based on source type
        source_type = source_config.get('type', 'csv')
        if source_type == 'csv':
            pipeline.add_extractor(CSVExtractor(source_config))
        elif source_type == 'database':
            pipeline.add_extractor(DatabaseExtractor(source_config))

        # Add transformers
        pipeline.add_transformer(DataCleaningTransformer())
        pipeline.add_transformer(DimensionTransformer(target_config))

        # Add loader
        pipeline.add_loader(DatabaseLoader(target_config))

        return pipeline

    @staticmethod
    def build_fact_pipeline(
        fact_name: str,
        source_config: Dict[str, Any],
        target_config: Dict[str, Any]
    ) -> ETLPipeline:
        """Build a pipeline for loading fact tables."""
        from .extractors.base_extractor import CSVExtractor, DatabaseExtractor
        from .transformers.base_transformer import DataCleaningTransformer, FactTransformer
        from .loaders.base_loader import IncrementalLoader

        pipeline = ETLPipeline(f"fact_{fact_name}")

        # Add extractor
        source_type = source_config.get('type', 'csv')
        if source_type == 'csv':
            pipeline.add_extractor(CSVExtractor(source_config))
        elif source_type == 'database':
            pipeline.add_extractor(DatabaseExtractor(source_config))

        # Add transformers
        pipeline.add_transformer(DataCleaningTransformer())
        pipeline.add_transformer(FactTransformer(target_config))

        # Add loader (incremental for facts)
        pipeline.add_loader(IncrementalLoader(target_config))

        return pipeline
