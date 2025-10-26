"""
Example: Initialize the data warehouse schema.
"""
import os
from dotenv import load_dotenv
from data_warehouse.schemas.star_schema import StarSchema

load_dotenv()


def main():
    """Initialize the data warehouse."""
    # Get database URL from environment
    database_url = os.getenv("DW_DATABASE_URL", "duckdb:///data_warehouse.db")

    print(f"Initializing data warehouse with URL: {database_url}")

    # Create star schema instance
    schema = StarSchema(database_url)

    # Create all tables
    print("\nCreating schema...")
    schema.create_schema()

    # Validate schema
    print("\nValidating schema...")
    validation = schema.validate_schema()
    print(f"Schema valid: {validation['is_valid']}")

    # Get schema information
    print("\nSchema Information:")
    schema_info = schema.get_schema_info()

    print(f"\nTotal tables: {schema_info['total_tables']}")

    print("\nDimension Tables:")
    for dim_name, dim_info in schema_info['dimensions'].items():
        print(f"  - {dim_name}: {dim_info['column_count']} columns")

    print("\nFact Tables:")
    for fact_name, fact_info in schema_info['facts'].items():
        print(f"  - {fact_name}: {fact_info['column_count']} columns")

    print("\nData warehouse initialized successfully!")


if __name__ == "__main__":
    main()
