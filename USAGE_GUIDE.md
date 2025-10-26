# Usage Guide

## Getting Started

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd AI
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your configuration
```

### Initial Setup

1. **Initialize the Data Warehouse:**
```bash
python examples/01_initialize_warehouse.py
```

2. **Load Sample Data:**
```bash
python examples/02_load_sample_data.py
```

## Using the AI Navigator

### Basic Query Navigation

```python
from ai_agent.agents.navigator import DataWarehouseNavigator
from data_warehouse.schemas.star_schema import StarSchema

# Setup
schema = StarSchema("duckdb:///data_warehouse.db")
schema_info = schema.get_schema_info()
navigator = DataWarehouseNavigator(api_key, schema_info)

# Ask questions in natural language
result = navigator.navigate("Show me top selling products this year")

# Get the SQL query
print(result['sql_query'])

# Get explanation
print(result['explanation'])
```

### Execute Generated Queries

```python
from data_warehouse.utils.db_manager import DatabaseManager

db_manager = DatabaseManager("duckdb:///data_warehouse.db")
results = navigator.execute_query(result['sql_query'], db_manager)

# Generate insights from results
insights = navigator.get_insights(results)
print(insights['key_findings'])
```

## Query Optimization

### Optimize a Query

```python
from ai_agent.agents.query_optimizer import QueryOptimizer

optimizer = QueryOptimizer(api_key)

# Optimize a query
result = optimizer.optimize_query(
    sql_query="SELECT * FROM fact_sales WHERE ...",
    schema_info=schema_info
)

print(result['optimized_query'])
print(result['improvements'])
```

### Explain a Query

```python
explanation = optimizer.explain_query(
    "SELECT c.name, SUM(s.total) FROM ..."
)

print(explanation['simple_explanation'])
print(explanation['detailed_steps'])
```

## ETL Pipeline

### Create a Simple Pipeline

```python
from etl.pipeline import ETLPipeline
from etl.extractors.base_extractor import CSVExtractor
from etl.transformers.base_transformer import DataCleaningTransformer
from etl.loaders.base_loader import DatabaseLoader

# Create pipeline
pipeline = ETLPipeline("my_pipeline")

# Add components
pipeline.add_extractor(CSVExtractor({'file_path': 'data.csv'}))
pipeline.add_transformer(DataCleaningTransformer())
pipeline.add_loader(DatabaseLoader({
    'connection_string': database_url,
    'table_name': 'my_table'
}))

# Execute
result = pipeline.execute()
```

### Use Pipeline Builder

```python
from etl.pipeline import PipelineBuilder

# Build dimension pipeline
pipeline = PipelineBuilder.build_dimension_pipeline(
    dimension_name='customer',
    source_config={'type': 'csv', 'file_path': 'customers.csv'},
    target_config={'connection_string': db_url, 'table_name': 'dim_customer'}
)

result = pipeline.execute()
```

## API Usage

### Start the API Server

```bash
python -m api.server
```

Or with uvicorn:
```bash
uvicorn api.server:app --host 0.0.0.0 --port 8000
```

### API Examples

**Navigate with Natural Language:**
```bash
curl -X POST "http://localhost:8000/navigate" \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the top 10 customers by revenue?"}'
```

**Execute a Query:**
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "SELECT * FROM dim_customer LIMIT 10"}'
```

**Optimize a Query:**
```bash
curl -X POST "http://localhost:8000/optimize" \
  -H "Content-Type: application/json" \
  -d '{"sql_query": "SELECT * FROM fact_sales WHERE date > ..."}'
```

**Get Schema Information:**
```bash
curl "http://localhost:8000/schema"
```

**Get Insights:**
```bash
curl "http://localhost:8000/insights?table=dim_customer&limit=100"
```

## Common Use Cases

### 1. Business Intelligence Reporting

```python
# Ask business questions
questions = [
    "What is our monthly revenue trend?",
    "Which products have declining sales?",
    "What is the customer lifetime value by segment?",
    "Show me inventory levels by location"
]

for question in questions:
    result = navigator.navigate(question)
    data = navigator.execute_query(result['sql_query'], db_manager)
    insights = navigator.get_insights(data)
    # Generate report...
```

### 2. Data Quality Monitoring

```python
from ai_agent.agents.data_analyzer import DataAnalyzer
import pandas as pd

analyzer = DataAnalyzer(api_key)

# Analyze data quality
df = pd.read_sql("SELECT * FROM dim_customer", engine)
quality_report = analyzer.analyze_data_quality(df, "dim_customer")

print(f"Quality Score: {quality_report['quality_score']}")
print(f"Critical Issues: {quality_report['critical_issues']}")
```

### 3. Query Performance Tuning

```python
# Collect frequently used queries
common_queries = [
    "SELECT ...",
    "SELECT ...",
]

# Get index recommendations
recommendations = optimizer.suggest_indexes(common_queries, schema_info)

for idx in recommendations['recommended_indexes']:
    print(f"CREATE INDEX ON {idx['table']}({','.join(idx['columns'])})")
```

### 4. Incremental Data Loading

```python
from etl.loaders.base_loader import IncrementalLoader

loader = IncrementalLoader({
    'connection_string': db_url,
    'table_name': 'fact_sales',
    'key_columns': ['transaction_id']
})

loader.load(new_data_df)  # Only new/changed records loaded
```

## Best Practices

1. **Always validate schema** before querying
2. **Use pagination** for large result sets
3. **Monitor query performance** and optimize regularly
4. **Implement incremental loading** for fact tables
5. **Keep conversation history** for context in AI navigation
6. **Clear AI agent history** when changing contexts
7. **Use appropriate grain** for fact tables
8. **Implement data quality checks** in ETL pipelines

## Troubleshooting

### Connection Issues
- Check database URL in `.env`
- Verify database is accessible
- Check firewall settings

### AI Agent Errors
- Verify API key is set correctly
- Check API rate limits
- Review schema information passed to agents

### ETL Pipeline Failures
- Check source data format
- Validate transformation logic
- Review loader configuration
- Check database permissions

## Performance Tips

1. **Use appropriate indexes** on dimension keys in fact tables
2. **Partition large fact tables** by date
3. **Implement aggregation tables** for common queries
4. **Use query result caching** for frequently accessed data
5. **Batch ETL operations** during off-peak hours
6. **Monitor query execution plans** regularly

## Additional Resources

- [Architecture Documentation](ARCHITECTURE.md)
- [API Documentation](http://localhost:8000/docs) (when server is running)
- [Examples Directory](examples/)
