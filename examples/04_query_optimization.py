"""
Example: Use AI to optimize SQL queries.
"""
import os
from dotenv import load_dotenv

from data_warehouse.schemas.star_schema import StarSchema
from ai_agent.agents.query_optimizer import QueryOptimizer

load_dotenv()


def main():
    """Demonstrate query optimization capabilities."""
    api_key = os.getenv("ANTHROPIC_API_KEY", "")

    if not api_key:
        print("Error: ANTHROPIC_API_KEY not set in environment")
        return

    # Initialize components
    database_url = os.getenv("DW_DATABASE_URL", "duckdb:///data_warehouse.db")
    schema = StarSchema(database_url)
    schema_info = schema.get_schema_info()

    optimizer = QueryOptimizer(api_key)

    # Example queries to optimize
    queries = [
        """
        SELECT c.customer_name, SUM(s.total_amount) as total
        FROM fact_sales s
        JOIN dim_customer c ON s.customer_key = c.id
        WHERE s.created_at > '2023-01-01'
        GROUP BY c.customer_name
        ORDER BY total DESC
        """,
        """
        SELECT *
        FROM fact_sales s, dim_product p, dim_date d
        WHERE s.product_key = p.id AND s.date_key = d.id
        AND d.year = 2023
        """,
    ]

    print("=" * 80)
    print("AI Query Optimizer Demo")
    print("=" * 80)

    for i, query in enumerate(queries, 1):
        print(f"\n\nQuery {i}:")
        print("-" * 80)
        print(query.strip())
        print("-" * 80)

        # Explain the query
        print("\n1. EXPLANATION:")
        explanation = optimizer.explain_query(query)
        if 'simple_explanation' in explanation:
            print(f"   {explanation['simple_explanation']}")
            if 'detailed_steps' in explanation:
                print("\n   Steps:")
                for step in explanation['detailed_steps']:
                    print(f"   - {step}")

        # Optimize the query
        print("\n2. OPTIMIZATION:")
        optimization = optimizer.optimize_query(query, schema_info)

        if 'optimized_query' in optimization:
            print(f"\n   Optimized SQL:")
            print(f"   {optimization['optimized_query']}")

        if 'improvements' in optimization:
            print(f"\n   Improvements made:")
            for improvement in optimization['improvements']:
                print(f"   - {improvement}")

        if 'performance_impact' in optimization:
            print(f"\n   Expected Performance Impact:")
            print(f"   {optimization['performance_impact']}")

        print("\n" + "=" * 80)

    # Index suggestions
    print("\n\nINDEX RECOMMENDATIONS:")
    print("-" * 80)
    index_suggestions = optimizer.suggest_indexes(queries, schema_info)

    if 'recommended_indexes' in index_suggestions:
        print("\nRecommended indexes:")
        for idx in index_suggestions['recommended_indexes']:
            print(f"\n  Table: {idx.get('table')}")
            print(f"  Columns: {', '.join(idx.get('columns', []))}")
            print(f"  Type: {idx.get('type')}")
            print(f"  Reason: {idx.get('reason')}")

    print("\nDemo complete!")


if __name__ == "__main__":
    main()
