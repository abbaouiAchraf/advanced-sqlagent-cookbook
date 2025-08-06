from pydantic import BaseModel, Field
from typing import Optional


class QueryRequest(BaseModel):
    """Enhanced query request with additional options."""
    question: str = Field(description="Natural language question about the database")
    limit_rows: int = Field(default=100, description="Maximum number of rows to return")
    include_explanation: bool = Field(default=True, description="Include SQL explanation in response")
    validate_before_execution: bool = Field(default=True, description="Validate SQL before execution")


class AdvancedAnalyticsRequest(BaseModel):
    """Advanced analytics request following PydanticAI patterns"""
    metric: str = Field(description="The metric to analyze (revenue, customers, orders, average)")
    groupby: Optional[str] = Field(default=None, description="Field to group by (country, product, category, date)")
    filter_condition: Optional[str] = Field(default=None, description="Filter condition (e.g., status='completed')")
    time_period: Optional[str] = Field(default=None, description="Time period filter (e.g., '2024-01', 'last_month')")
    order_by: str = Field(default="DESC", description="Sort order (ASC or DESC)")
    limit: int = Field(default=10, description="Number of results to return")