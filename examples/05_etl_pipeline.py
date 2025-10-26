"""
Example: Create and run an ETL pipeline.
"""
import os
import pandas as pd
from dotenv import load_dotenv

from etl.pipeline import PipelineBuilder
from etl.extractors.base_extractor import CSVExtractor
from etl.transformers.base_transformer import DataCleaningTransformer, DimensionTransformer
from etl.loaders.base_loader import DatabaseLoader

load_dotenv()


def create_sample_csv():
    """Create a sample CSV file for demonstration."""
    data = {
        'customer_id': [f'CUST{i:05d}' for i in range(200, 220)],
        'name': [f'Customer {i}' for i in range(200, 220)],
        'email': [f'customer{i}@example.com' for i in range(200, 220)],
        'segment': ['Retail'] * 10 + ['Corporate'] * 10,
        'city': ['Boston'] * 20,
        'state': ['MA'] * 20,
    }

    df = pd.DataFrame(data)
    df.to_csv('/tmp/new_customers.csv', index=False)
    print("Sample CSV created at: /tmp/new_customers.csv")


def main():
    """Demonstrate ETL pipeline creation and execution."""
    database_url = os.getenv("DW_DATABASE_URL", "duckdb:///data_warehouse.db")

    print("=" * 80)
    print("ETL Pipeline Demo")
    print("=" * 80)

    # Create sample data
    print("\n1. Creating sample data...")
    create_sample_csv()

    # Build dimension pipeline
    print("\n2. Building dimension pipeline...")

    source_config = {
        'file_path': '/tmp/new_customers.csv',
        'type': 'csv'
    }

    target_config = {
        'connection_string': database_url,
        'table_name': 'dim_customer',
        'column_mapping': {
            'customer_id': 'customer_key',
            'name': 'customer_name'
        },
        'add_timestamps': True
    }

    pipeline = PipelineBuilder.build_dimension_pipeline(
        'customer',
        source_config,
        target_config
    )

    # Execute pipeline
    print("\n3. Executing pipeline...")
    result = pipeline.execute()

    # Display results
    print("\n4. Pipeline Results:")
    print(f"   Status: {result['status']}")
    print(f"   Rows processed: {result.get('rows_processed', 'N/A')}")
    print(f"   Extractors: {result.get('extractors', 'N/A')}")
    print(f"   Transformers: {result.get('transformers', 'N/A')}")
    print(f"   Loaders: {result.get('loaders', 'N/A')}")

    if result['status'] == 'failed':
        print(f"   Error: {result.get('error')}")

    print("\n" + "=" * 80)
    print("ETL Pipeline Demo Complete!")


if __name__ == "__main__":
    main()
