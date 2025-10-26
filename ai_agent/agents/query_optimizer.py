"""
AI-powered query optimizer for the data warehouse.
"""
from typing import Dict, Any, List, Optional
from anthropic import Anthropic
from loguru import logger
import json


class QueryOptimizer:
    """AI agent for optimizing SQL queries."""

    def __init__(self, api_key: str):
        """Initialize the query optimizer."""
        self.client = Anthropic(api_key=api_key)
        self.logger = logger

    def optimize_query(self, sql_query: str, schema_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Optimize a SQL query for better performance.

        Args:
            sql_query: The SQL query to optimize
            schema_info: Information about database schema and indexes

        Returns:
            Dict containing optimized query and explanation
        """
        self.logger.info("Optimizing SQL query")

        system_prompt = """You are an expert SQL query optimizer with deep knowledge of:
- Query execution plans
- Index usage and optimization
- Join strategies
- Query rewriting techniques
- Performance tuning

Analyze the provided SQL query and suggest optimizations.
Consider:
1. Index usage
2. Join order and type
3. WHERE clause optimization
4. Subquery vs JOIN decisions
5. Unnecessary columns in SELECT
6. Potential use of CTEs
7. Aggregation optimizations

Format your response as JSON:
{
    "optimized_query": "the optimized SQL",
    "improvements": ["list of improvements made"],
    "explanation": "detailed explanation of changes",
    "performance_impact": "estimated performance improvement",
    "additional_recommendations": ["other suggestions"]
}
"""

        user_prompt = f"""Optimize this SQL query:

```sql
{sql_query}
```

Schema information:
{json.dumps(schema_info, indent=2)}

Provide optimization suggestions and the optimized query."""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4096,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}]
            )

            result = self._parse_response(response.content[0].text)
            result['original_query'] = sql_query

            return result

        except Exception as e:
            self.logger.error(f"Error optimizing query: {e}")
            return {
                'error': str(e),
                'optimized_query': sql_query,
                'improvements': []
            }

    def explain_query(self, sql_query: str) -> Dict[str, Any]:
        """
        Explain what a SQL query does in plain English.

        Args:
            sql_query: The SQL query to explain

        Returns:
            Dict containing explanation
        """
        system_prompt = """You are an expert at explaining SQL queries in simple, non-technical language.
Break down complex queries into understandable steps.
Explain what data is being retrieved and how it's being processed."""

        user_prompt = f"""Explain this SQL query in simple terms:

```sql
{sql_query}
```

Provide:
1. What data is being retrieved
2. Step-by-step breakdown of the query logic
3. What the results will look like
4. Any important details about performance or complexity

Format as JSON:
{{
    "simple_explanation": "one sentence summary",
    "detailed_steps": ["step1", "step2", ...],
    "result_description": "what the results represent",
    "complexity": "low/medium/high"
}}
"""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=2048,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}]
            )

            return self._parse_response(response.content[0].text)

        except Exception as e:
            self.logger.error(f"Error explaining query: {e}")
            return {'error': str(e)}

    def suggest_indexes(self, queries: List[str], schema_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Suggest database indexes based on common queries.

        Args:
            queries: List of frequently executed queries
            schema_info: Database schema information

        Returns:
            Dict containing index suggestions
        """
        system_prompt = """You are a database indexing expert.
Analyze queries and suggest optimal indexes to improve performance.
Consider:
- WHERE clause columns
- JOIN columns
- ORDER BY columns
- Composite vs single-column indexes
- Index selectivity"""

        queries_text = "\n\n".join([f"Query {i+1}:\n{q}" for i, q in enumerate(queries)])

        user_prompt = f"""Analyze these queries and suggest indexes:

{queries_text}

Schema:
{json.dumps(schema_info, indent=2)}

Provide index recommendations as JSON:
{{
    "recommended_indexes": [
        {{"table": "table_name", "columns": ["col1", "col2"], "type": "btree", "reason": "why this index helps"}}
    ],
    "priority": "high/medium/low",
    "estimated_impact": "description of performance impact"
}}
"""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=3072,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}]
            )

            return self._parse_response(response.content[0].text)

        except Exception as e:
            self.logger.error(f"Error suggesting indexes: {e}")
            return {'error': str(e)}

    def _parse_response(self, response: str) -> Dict[str, Any]:
        """Parse AI response as JSON."""
        try:
            start = response.find('{')
            end = response.rfind('}') + 1

            if start != -1 and end > start:
                json_str = response[start:end]
                return json.loads(json_str)
            else:
                return {'explanation': response}
        except json.JSONDecodeError:
            return {'explanation': response}
