"""
AI Agent for navigating and querying the data warehouse.
"""
from typing import Dict, Any, List, Optional
import json
from anthropic import Anthropic
from loguru import logger


class DataWarehouseNavigator:
    """AI agent for navigating the data warehouse using natural language."""

    def __init__(self, api_key: str, schema_info: Dict[str, Any]):
        """
        Initialize the navigator agent.

        Args:
            api_key: Anthropic API key
            schema_info: Information about the data warehouse schema
        """
        self.client = Anthropic(api_key=api_key)
        self.schema_info = schema_info
        self.conversation_history = []
        self.logger = logger

    def navigate(self, user_query: str) -> Dict[str, Any]:
        """
        Navigate the data warehouse based on natural language query.

        Args:
            user_query: Natural language question or request

        Returns:
            Dict containing SQL query, explanation, and suggested actions
        """
        self.logger.info(f"Processing query: {user_query}")

        # Build the system prompt with schema information
        system_prompt = self._build_system_prompt()

        # Add user query to conversation
        self.conversation_history.append({
            "role": "user",
            "content": user_query
        })

        # Call Claude API
        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4096,
                system=system_prompt,
                messages=self.conversation_history
            )

            assistant_message = response.content[0].text

            # Add assistant response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })

            # Parse the response
            result = self._parse_response(assistant_message)
            result['raw_response'] = assistant_message

            return result

        except Exception as e:
            self.logger.error(f"Error processing query: {e}")
            return {
                'error': str(e),
                'sql_query': None,
                'explanation': None
            }

    def _build_system_prompt(self) -> str:
        """Build the system prompt with schema information."""
        schema_description = json.dumps(self.schema_info, indent=2)

        return f"""You are an expert data warehouse navigator and SQL query generator.
You help users explore and query a data warehouse using natural language.

DATA WAREHOUSE SCHEMA:
{schema_description}

Your responsibilities:
1. Understand natural language queries about the data
2. Generate accurate SQL queries to retrieve the requested data
3. Explain the query logic and what data will be returned
4. Suggest related queries or insights the user might find interesting
5. Help users understand the data warehouse structure

When responding to queries:
- Always provide a SQL query when data retrieval is requested
- Explain the query in simple terms
- Consider performance implications
- Suggest optimizations when relevant
- Format your response as JSON with these fields:
  {{
    "sql_query": "the SQL query",
    "explanation": "plain English explanation",
    "suggested_questions": ["list", "of", "related", "questions"],
    "data_summary": "what kind of data will be returned"
  }}

If the query is ambiguous, ask for clarification.
If a query cannot be answered with the available schema, explain why and suggest alternatives.
"""

    def _parse_response(self, response: str) -> Dict[str, Any]:
        """Parse the AI response into structured data."""
        try:
            # Try to extract JSON from the response
            start = response.find('{')
            end = response.rfind('}') + 1

            if start != -1 and end > start:
                json_str = response[start:end]
                return json.loads(json_str)
            else:
                # If no JSON found, return the raw response
                return {
                    'sql_query': None,
                    'explanation': response,
                    'suggested_questions': [],
                    'data_summary': None
                }
        except json.JSONDecodeError:
            return {
                'sql_query': None,
                'explanation': response,
                'suggested_questions': [],
                'data_summary': None
            }

    def execute_query(self, sql_query: str, db_manager) -> List[Dict]:
        """
        Execute a generated SQL query against the data warehouse.

        Args:
            sql_query: SQL query to execute
            db_manager: DatabaseManager instance

        Returns:
            Query results as list of dictionaries
        """
        try:
            self.logger.info(f"Executing query: {sql_query}")
            results = db_manager.execute_query(sql_query)
            self.logger.info(f"Query returned {len(results)} rows")
            return results
        except Exception as e:
            self.logger.error(f"Query execution failed: {e}")
            raise

    def get_insights(self, data: List[Dict]) -> Dict[str, Any]:
        """
        Generate insights from query results using AI.

        Args:
            data: Query results

        Returns:
            Dict containing insights and analysis
        """
        if not data:
            return {'insights': 'No data available for analysis'}

        # Convert data to a summary for the AI
        data_summary = {
            'row_count': len(data),
            'columns': list(data[0].keys()) if data else [],
            'sample_rows': data[:5]  # First 5 rows as sample
        }

        prompt = f"""Analyze this data and provide insights:

{json.dumps(data_summary, indent=2, default=str)}

Provide:
1. Key findings and trends
2. Interesting patterns or anomalies
3. Suggested follow-up questions or analyses
4. Visualization recommendations

Format your response as JSON:
{{
    "key_findings": ["finding1", "finding2", ...],
    "patterns": ["pattern1", "pattern2", ...],
    "follow_up_questions": ["question1", "question2", ...],
    "visualization_suggestions": ["suggestion1", "suggestion2", ...]
}}
"""

        self.conversation_history.append({
            "role": "user",
            "content": prompt
        })

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=2048,
                messages=self.conversation_history
            )

            assistant_message = response.content[0].text
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })

            return self._parse_response(assistant_message)

        except Exception as e:
            self.logger.error(f"Error generating insights: {e}")
            return {'error': str(e)}

    def clear_history(self):
        """Clear the conversation history."""
        self.conversation_history = []
        self.logger.info("Conversation history cleared")
