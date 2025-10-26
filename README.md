# AI-Powered Data Warehouse System

A comprehensive data warehouse modeling and architecture system with AI agents for intelligent data navigation and querying.

## Features

- **Star Schema Architecture**: Optimized dimensional modeling with fact and dimension tables
- **AI-Powered Navigation**: Natural language querying and intelligent data exploration
- **ETL Pipeline**: Configurable Extract, Transform, Load processes
- **Flexible Schema**: Support for multiple data warehouse patterns
- **Query Optimization**: AI-assisted query generation and optimization
- **RESTful API**: Easy integration with external systems

## Architecture

```
data-warehouse/
├── models/              # Data warehouse schemas and models
├── etl/                # ETL pipeline components
├── ai_agent/           # AI navigation and query agents
├── api/                # REST API endpoints
├── config/             # Configuration files
└── examples/           # Usage examples
```

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Initialize the data warehouse
python -m data_warehouse.init

# Start the AI agent
python -m ai_agent.navigator

# Run the API server
python -m api.server
```

## Usage

See `examples/` directory for detailed usage examples.

## License

MIT
