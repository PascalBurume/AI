# Quick Start Guide

Get up and running with the AI Data Warehouse in 5 minutes!

## Prerequisites

- Python 3.9 or higher
- pip package manager
- Anthropic API key (for AI features)

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd AI

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

## Quick Setup

### 1. Initialize the Data Warehouse (30 seconds)

```bash
python cli.py init
```

This creates all dimension and fact tables in your data warehouse.

### 2. Load Sample Data (1 minute)

```bash
python examples/02_load_sample_data.py
```

This loads sample data including:
- 365 days of date dimension
- 100 customers
- 50 products
- 20 locations
- 1000 sales transactions

### 3. Try the AI Navigator (2 minutes)

```bash
# Ask questions in natural language
python cli.py ask "Show me the top 10 customers by total sales"

python cli.py ask "What are the sales trends by month?"

python cli.py ask "Which products are selling best?"
```

## What You Get

### 1. Star Schema Data Warehouse
- 5 dimension tables (Date, Customer, Product, Location, Time)
- 3 fact tables (Sales, Inventory, Customer Activity)
- Optimized for analytical queries

### 2. AI-Powered Navigation
- Natural language to SQL translation
- Intelligent query generation
- Automatic insights from data

### 3. Query Optimization
- AI-powered SQL optimization
- Query explanation in plain English
- Index recommendations

### 4. ETL Pipeline
- Extract from CSV, databases, APIs
- Transform with cleaning, validation, aggregation
- Load with incremental updates

### 5. REST API
- Full API for all features
- FastAPI with automatic docs
- Easy integration with other tools

## Example Workflows

### Workflow 1: Business Analysis

```bash
# Start interactive CLI
python cli.py ask "What is our total revenue by product category?"

# Get insights
python cli.py ask "Which customer segment is most profitable?"

# Analyze trends
python cli.py ask "Show monthly sales growth rate"
```

### Workflow 2: Query Optimization

```bash
# Optimize a slow query
python cli.py optimize "SELECT * FROM fact_sales JOIN dim_customer ON ..."

# Get explanation
python cli.py query "SELECT customer_name, SUM(total_amount) FROM ..." --limit 10
```

### Workflow 3: API Usage

```bash
# Start API server
python cli.py serve

# Access API docs
# Open browser to: http://localhost:8000/docs

# Use the API
curl -X POST "http://localhost:8000/navigate" \
  -H "Content-Type: application/json" \
  -d '{"question": "Top selling products?"}'
```

## Example Questions to Ask

Try asking these questions:

1. **Sales Analysis:**
   - "What are our top 10 customers by revenue?"
   - "Show me sales by product category"
   - "What is the average order value?"

2. **Trend Analysis:**
   - "Show monthly revenue trends"
   - "Which products have declining sales?"
   - "What are the busiest sales days?"

3. **Customer Analysis:**
   - "How many customers are in each segment?"
   - "What is the average customer lifetime value?"
   - "Which customers haven't purchased recently?"

4. **Product Analysis:**
   - "Which products have the highest profit margin?"
   - "What are the best-selling product categories?"
   - "Show me inventory levels by location"

## CLI Commands

```bash
# Initialize warehouse
python cli.py init

# View schema
python cli.py schema

# Execute SQL
python cli.py query "SELECT * FROM dim_customer LIMIT 10"

# Ask questions
python cli.py ask "Your question here"

# Optimize queries
python cli.py optimize "YOUR SQL QUERY"

# Start API server
python cli.py serve

# System information
python cli.py info
```

## Next Steps

1. **Load Your Own Data:**
   - See `examples/05_etl_pipeline.py`
   - Create custom extractors, transformers, and loaders

2. **Explore the API:**
   - Start server: `python cli.py serve`
   - Visit: http://localhost:8000/docs

3. **Read Documentation:**
   - [Architecture](ARCHITECTURE.md) - System design
   - [Usage Guide](USAGE_GUIDE.md) - Detailed examples
   - [Examples](examples/) - Code samples

4. **Customize:**
   - Add your own dimension/fact tables
   - Create custom AI prompts
   - Build custom ETL pipelines

## Troubleshooting

**API Key Not Set:**
```bash
export ANTHROPIC_API_KEY="your-key-here"
# Or add to .env file
```

**Database Connection Issues:**
```bash
# Check your .env file
cat .env

# Verify database URL is correct
DW_DATABASE_URL=duckdb:///data_warehouse.db
```

**Import Errors:**
```bash
# Make sure all dependencies are installed
pip install -r requirements.txt
```

## Support

- Documentation: See `ARCHITECTURE.md` and `USAGE_GUIDE.md`
- Examples: Check the `examples/` directory
- Issues: Report bugs and request features

## Key Features at a Glance

✓ Star schema data warehouse
✓ AI-powered natural language queries
✓ Automatic SQL generation
✓ Query optimization and explanation
✓ ETL pipeline framework
✓ REST API with FastAPI
✓ CLI for easy interaction
✓ Sample data included
✓ Comprehensive documentation
✓ Production-ready architecture

Happy analyzing! 🚀
