# Data Warehouse Architecture

## Overview

This system implements a modern, AI-powered data warehouse with intelligent navigation and querying capabilities.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        Data Sources                             │
│  (CSV, Databases, APIs, Streaming)                             │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                      ETL Pipeline                               │
│  ┌──────────┐   ┌─────────────┐   ┌──────────┐                │
│  │Extractors├──►│Transformers ├──►│ Loaders  │                │
│  └──────────┘   └─────────────┘   └──────────┘                │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Data Warehouse                                │
│  ┌────────────────────────────────────────────────┐            │
│  │            Star Schema                         │            │
│  │  ┌──────────────┐      ┌──────────────┐       │            │
│  │  │ Dimensions   │      │  Facts       │       │            │
│  │  │              │      │              │       │            │
│  │  │ - Date       │      │ - Sales      │       │            │
│  │  │ - Customer   │◄─────┤ - Inventory  │       │            │
│  │  │ - Product    │      │ - Activity   │       │            │
│  │  │ - Location   │      │              │       │            │
│  │  └──────────────┘      └──────────────┘       │            │
│  └────────────────────────────────────────────────┘            │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    AI Agent Layer                               │
│  ┌───────────────┐  ┌──────────────┐  ┌─────────────┐         │
│  │   Navigator   │  │  Optimizer   │  │  Analyzer   │         │
│  │               │  │              │  │             │         │
│  │ NL to SQL     │  │ Query Opt    │  │ Data Quality│         │
│  │ Insights      │  │ Explain      │  │ Anomalies   │         │
│  └───────────────┘  └──────────────┘  └─────────────┘         │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                      REST API                                   │
│  /navigate  /query  /optimize  /analyze  /insights             │
└─────────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Data Warehouse Models

**Star Schema Implementation**
- Central fact tables surrounded by dimension tables
- Optimized for analytical queries
- Support for slowly changing dimensions

**Dimension Tables:**
- `dim_date`: Date/calendar attributes
- `dim_customer`: Customer information
- `dim_product`: Product catalog
- `dim_location`: Geographic data
- `dim_time`: Time of day attributes

**Fact Tables:**
- `fact_sales`: Transaction-level sales data
- `fact_inventory`: Inventory snapshots
- `fact_customer_activity`: Customer interaction events

### 2. ETL Pipeline

**Extractors:**
- CSV files
- Relational databases
- REST APIs
- Extensible for additional sources

**Transformers:**
- Data cleaning and validation
- Dimension table transformations
- Fact table transformations
- Aggregation and rollup

**Loaders:**
- Database loading with chunking
- Incremental loading with change detection
- CSV export capabilities

### 3. AI Agent System

**Navigator Agent:**
- Natural language to SQL translation
- Context-aware query generation
- Insight generation from results
- Conversational follow-ups

**Query Optimizer:**
- SQL query optimization
- Query explanation in plain English
- Index recommendations
- Performance impact analysis

**Data Analyzer:**
- Data quality assessment
- Anomaly detection
- Pattern recognition
- Aggregation recommendations

### 4. API Layer

**RESTful Endpoints:**
- Schema management
- Data querying
- AI navigation
- Query optimization
- Data analysis

## Design Patterns

### Star Schema
- Denormalized dimension tables for fast reads
- Normalized fact tables for efficient storage
- Foreign key relationships for referential integrity

### ETL Pipeline Pattern
- Modular, composable components
- Builder pattern for pipeline construction
- Strategy pattern for different source/target types

### AI Agent Pattern
- Conversational state management
- Context-aware prompt engineering
- Structured output parsing

## Scalability Considerations

1. **Database:**
   - Connection pooling
   - Query result pagination
   - Indexed foreign keys

2. **ETL:**
   - Batch processing with configurable chunk sizes
   - Incremental loading to minimize full refreshes
   - Parallel processing capabilities

3. **AI Agents:**
   - Lazy initialization
   - Conversation history management
   - Response caching opportunities

## Security

1. **API Security:**
   - Environment-based configuration
   - API key management
   - Input validation

2. **Database Security:**
   - Parameterized queries
   - Connection string encryption
   - Role-based access (to be implemented)

## Technology Stack

- **Database:** PostgreSQL, DuckDB
- **ORM:** SQLAlchemy
- **Data Processing:** Pandas, NumPy
- **AI:** Anthropic Claude
- **API:** FastAPI
- **Configuration:** Pydantic Settings
- **Logging:** Loguru

## Future Enhancements

1. Real-time data ingestion
2. Data versioning and lineage tracking
3. Advanced visualization capabilities
4. Machine learning model integration
5. Multi-tenancy support
6. Advanced security and access control
7. Data governance features
8. Query result caching
9. Distributed processing support
10. Advanced monitoring and alerting
