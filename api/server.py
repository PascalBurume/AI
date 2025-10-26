"""
FastAPI server for data warehouse API.
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import os
from dotenv import load_dotenv

from data_warehouse.schemas.star_schema import StarSchema
from data_warehouse.utils.db_manager import DatabaseManager
from ai_agent.agents.navigator import DataWarehouseNavigator
from ai_agent.agents.query_optimizer import QueryOptimizer
from ai_agent.agents.data_analyzer import DataAnalyzer

load_dotenv()

app = FastAPI(
    title="AI Data Warehouse API",
    description="API for AI-powered data warehouse navigation and querying",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
DATABASE_URL = os.getenv("DW_DATABASE_URL", "duckdb:///data_warehouse.db")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

star_schema = StarSchema(DATABASE_URL)
db_manager = DatabaseManager(DATABASE_URL)

# AI agents will be initialized on first use
navigator = None
optimizer = None
analyzer = None


def get_navigator():
    """Get or create navigator instance."""
    global navigator
    if navigator is None:
        schema_info = star_schema.get_schema_info()
        navigator = DataWarehouseNavigator(ANTHROPIC_API_KEY, schema_info)
    return navigator


def get_optimizer():
    """Get or create optimizer instance."""
    global optimizer
    if optimizer is None:
        optimizer = QueryOptimizer(ANTHROPIC_API_KEY)
    return optimizer


def get_analyzer():
    """Get or create analyzer instance."""
    global analyzer
    if analyzer is None:
        analyzer = DataAnalyzer(ANTHROPIC_API_KEY)
    return analyzer


# Request/Response Models
class QueryRequest(BaseModel):
    query: str


class NavigateRequest(BaseModel):
    question: str


class OptimizeRequest(BaseModel):
    sql_query: str


class AnalyzeRequest(BaseModel):
    table_name: str
    column: Optional[str] = None


# API Endpoints

@app.get("/")
async def root():
    """API root endpoint."""
    return {
        "message": "AI Data Warehouse API",
        "version": "1.0.0",
        "endpoints": {
            "schema": "/schema",
            "navigate": "/navigate",
            "query": "/query",
            "optimize": "/optimize",
            "analyze": "/analyze"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/schema")
async def get_schema():
    """Get data warehouse schema information."""
    try:
        schema_info = star_schema.get_schema_info()
        validation = star_schema.validate_schema()
        return {
            "schema": schema_info,
            "validation": validation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/schema/create")
async def create_schema():
    """Create data warehouse schema."""
    try:
        star_schema.create_schema()
        return {"message": "Schema created successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/dimensions/{dimension_name}")
async def get_dimension_data(
    dimension_name: str,
    limit: int = Query(default=100, ge=1, le=1000)
):
    """Get data from a dimension table."""
    try:
        data = star_schema.get_dimension_data(dimension_name, limit)
        return {
            "dimension": dimension_name,
            "count": len(data),
            "data": data
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/facts/{fact_name}")
async def get_fact_data(
    fact_name: str,
    limit: int = Query(default=100, ge=1, le=1000)
):
    """Get data from a fact table."""
    try:
        data = star_schema.get_fact_data(fact_name, limit)
        return {
            "fact": fact_name,
            "count": len(data),
            "data": data
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/navigate")
async def navigate_warehouse(request: NavigateRequest):
    """Navigate the data warehouse using natural language."""
    try:
        nav = get_navigator()
        result = nav.navigate(request.question)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query")
async def execute_query(request: QueryRequest):
    """Execute a SQL query against the data warehouse."""
    try:
        results = db_manager.execute_query(request.query)
        return {
            "query": request.query,
            "count": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/optimize")
async def optimize_query(request: OptimizeRequest):
    """Optimize a SQL query."""
    try:
        opt = get_optimizer()
        schema_info = star_schema.get_schema_info()
        result = opt.optimize_query(request.sql_query, schema_info)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/explain")
async def explain_query(request: QueryRequest):
    """Explain what a SQL query does."""
    try:
        opt = get_optimizer()
        result = opt.explain_query(request.query)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyze/quality")
async def analyze_data_quality(request: AnalyzeRequest):
    """Analyze data quality for a table."""
    try:
        # This would need actual data - simplified for now
        return {
            "message": "Data quality analysis",
            "table": request.table_name,
            "note": "Requires data to be loaded in the warehouse"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/insights")
async def get_insights(
    table: str = Query(..., description="Table name to analyze"),
    limit: int = Query(default=100, ge=1, le=1000)
):
    """Get AI-generated insights about data."""
    try:
        # Get data
        if table.startswith('dim_'):
            data = star_schema.get_dimension_data(table.replace('dim_', ''), limit)
        elif table.startswith('fact_'):
            data = star_schema.get_fact_data(table.replace('fact_', ''), limit)
        else:
            raise ValueError("Table must start with 'dim_' or 'fact_'")

        # Generate insights
        nav = get_navigator()
        insights = nav.get_insights(data)

        return {
            "table": table,
            "insights": insights
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", 8000))
    )
