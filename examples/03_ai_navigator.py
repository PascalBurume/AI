"""
Example: Use AI agent to navigate the data warehouse.
"""
import os
import json
from dotenv import load_dotenv

from data_warehouse.schemas.star_schema import StarSchema
from data_warehouse.utils.db_manager import DatabaseManager
from ai_agent.agents.navigator import DataWarehouseNavigator

load_dotenv()


def main():
    """Demonstrate AI navigation capabilities."""
    # Setup
    database_url = os.getenv("DW_DATABASE_URL", "duckdb:///data_warehouse.db")
    api_key = os.getenv("ANTHROPIC_API_KEY", "")

    if not api_key:
        print("Error: ANTHROPIC_API_KEY not set in environment")
        return

    # Initialize components
    schema = StarSchema(database_url)
    db_manager = DatabaseManager(database_url)
    schema_info = schema.get_schema_info()

    # Create navigator
    navigator = DataWarehouseNavigator(api_key, schema_info)

    # Example queries
    queries = [
        "Show me total sales by product category",
        "Which customers have made the most purchases?",
        "What are the top selling products in the last quarter?",
        "Show me monthly sales trends",
        "Which locations have the highest revenue?"
    ]

    print("=" * 80)
    print("AI Data Warehouse Navigator Demo")
    print("=" * 80)

    for query in queries:
        print(f"\nQuestion: {query}")
        print("-" * 80)

        # Navigate
        result = navigator.navigate(query)

        if 'error' in result:
            print(f"Error: {result['error']}")
            continue

        # Display results
        if result.get('sql_query'):
            print(f"\nGenerated SQL:\n{result['sql_query']}")

        if result.get('explanation'):
            print(f"\nExplanation:\n{result['explanation']}")

        if result.get('suggested_questions'):
            print(f"\nSuggested follow-up questions:")
            for sq in result['suggested_questions']:
                print(f"  - {sq}")

        # Execute the query if SQL was generated
        if result.get('sql_query'):
            try:
                query_results = navigator.execute_query(
                    result['sql_query'],
                    db_manager
                )
                print(f"\nResults ({len(query_results)} rows):")
                # Show first 5 results
                for row in query_results[:5]:
                    print(f"  {row}")

                # Generate insights
                if query_results:
                    print("\nGenerating insights...")
                    insights = navigator.get_insights(query_results)
                    if 'key_findings' in insights:
                        print("\nKey Findings:")
                        for finding in insights.get('key_findings', []):
                            print(f"  - {finding}")

            except Exception as e:
                print(f"Query execution error: {e}")

        print("\n" + "=" * 80)

    print("\nDemo complete!")


if __name__ == "__main__":
    main()
