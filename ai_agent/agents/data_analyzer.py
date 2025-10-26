"""
AI agent for analyzing data warehouse content and patterns.
"""
from typing import Dict, Any, List, Optional
from anthropic import Anthropic
from loguru import logger
import json
import pandas as pd


class DataAnalyzer:
    """AI agent for analyzing data warehouse data."""

    def __init__(self, api_key: str):
        """Initialize the data analyzer."""
        self.client = Anthropic(api_key=api_key)
        self.logger = logger

    def analyze_data_quality(self, data: pd.DataFrame, table_name: str) -> Dict[str, Any]:
        """
        Analyze data quality issues in a dataset.

        Args:
            data: DataFrame to analyze
            table_name: Name of the table

        Returns:
            Dict containing data quality analysis
        """
        self.logger.info(f"Analyzing data quality for {table_name}")

        # Generate data profile
        profile = {
            'table_name': table_name,
            'row_count': len(data),
            'column_count': len(data.columns),
            'columns': {},
            'missing_values': {},
            'data_types': {}
        }

        for col in data.columns:
            profile['columns'][col] = {
                'type': str(data[col].dtype),
                'missing_count': int(data[col].isna().sum()),
                'missing_percentage': float(data[col].isna().sum() / len(data) * 100),
                'unique_count': int(data[col].nunique()),
                'sample_values': data[col].dropna().head(3).tolist()
            }

        system_prompt = """You are a data quality expert.
Analyze data profiles and identify quality issues, anomalies, and improvement opportunities.
Focus on:
- Missing values and patterns
- Data type inconsistencies
- Outliers and anomalies
- Referential integrity
- Data completeness
- Standardization issues"""

        user_prompt = f"""Analyze this data profile for quality issues:

{json.dumps(profile, indent=2, default=str)}

Provide analysis as JSON:
{{
    "quality_score": "0-100",
    "critical_issues": ["issue1", "issue2"],
    "warnings": ["warning1", "warning2"],
    "recommendations": ["recommendation1", "recommendation2"],
    "summary": "overall assessment"
}}
"""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=3072,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}]
            )

            result = self._parse_response(response.content[0].text)
            result['profile'] = profile

            return result

        except Exception as e:
            self.logger.error(f"Error analyzing data quality: {e}")
            return {'error': str(e), 'profile': profile}

    def detect_anomalies(self, data: pd.DataFrame, column: str) -> Dict[str, Any]:
        """
        Detect anomalies in a specific column.

        Args:
            data: DataFrame containing the data
            column: Column name to analyze

        Returns:
            Dict containing anomaly detection results
        """
        if column not in data.columns:
            return {'error': f'Column {column} not found'}

        col_data = data[column].dropna()

        # Calculate statistics
        stats = {
            'column': column,
            'count': len(col_data),
            'mean': float(col_data.mean()) if pd.api.types.is_numeric_dtype(col_data) else None,
            'std': float(col_data.std()) if pd.api.types.is_numeric_dtype(col_data) else None,
            'min': float(col_data.min()) if pd.api.types.is_numeric_dtype(col_data) else None,
            'max': float(col_data.max()) if pd.api.types.is_numeric_dtype(col_data) else None,
            'unique_count': int(col_data.nunique()),
            'sample_values': col_data.head(10).tolist()
        }

        system_prompt = """You are an anomaly detection expert.
Analyze statistical data and identify potential anomalies, outliers, and unusual patterns.
Consider both statistical and business logic perspectives."""

        user_prompt = f"""Analyze this column for anomalies:

{json.dumps(stats, indent=2, default=str)}

Identify:
1. Statistical outliers
2. Unusual patterns
3. Data integrity issues
4. Business rule violations

Format as JSON:
{{
    "anomalies_detected": true/false,
    "anomaly_list": ["description of each anomaly"],
    "severity": "low/medium/high",
    "recommended_actions": ["action1", "action2"]
}}
"""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=2048,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}]
            )

            result = self._parse_response(response.content[0].text)
            result['statistics'] = stats

            return result

        except Exception as e:
            self.logger.error(f"Error detecting anomalies: {e}")
            return {'error': str(e)}

    def recommend_aggregations(self, schema_info: Dict[str, Any], use_case: str) -> Dict[str, Any]:
        """
        Recommend useful aggregations based on schema and use case.

        Args:
            schema_info: Information about the data warehouse schema
            use_case: Description of the business use case

        Returns:
            Dict containing aggregation recommendations
        """
        system_prompt = """You are a data warehouse design expert.
Recommend useful aggregations, rollups, and summary tables based on schema and business needs.
Consider:
- Common analytical queries
- Performance optimization
- Business reporting needs
- Different grain levels"""

        user_prompt = f"""Recommend aggregations for this use case:

Use Case: {use_case}

Schema:
{json.dumps(schema_info, indent=2)}

Provide recommendations as JSON:
{{
    "recommended_aggregations": [
        {{
            "name": "aggregation_name",
            "description": "what it provides",
            "grain": "aggregation level",
            "measures": ["measure1", "measure2"],
            "dimensions": ["dim1", "dim2"],
            "refresh_frequency": "daily/hourly/real-time"
        }}
    ],
    "benefits": "expected benefits",
    "implementation_priority": ["agg1", "agg2"]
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
            self.logger.error(f"Error recommending aggregations: {e}")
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
                return {'analysis': response}
        except json.JSONDecodeError:
            return {'analysis': response}
