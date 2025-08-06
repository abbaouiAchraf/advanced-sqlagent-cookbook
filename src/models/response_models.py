from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Union
from typing_extensions import Annotated
from annotated_types import MinLen


class Success(BaseModel):
    """Response when SQL could be successfully generated and executed."""
    sql_query: Annotated[str, MinLen(1)] = Field(description="The generated SQL query")
    explanation: str = Field(default="", description="Explanation of the SQL query and its purpose")
    data: List[Dict[str, Any]] = Field(description="Query result data")
    row_count: int = Field(description="Number of rows returned")
    execution_time_ms: Optional[float] = Field(default=None, description="Query execution time in milliseconds")


class InvalidRequest(BaseModel):
    """Response when the user input didn't include enough information to generate SQL."""
    error_message: str = Field(description="Detailed error message explaining why SQL couldn't be generated")
    suggested_questions: List[str] = Field(default_factory=list, description="Suggested alternative questions")


class DangerousQuery(BaseModel):
    """Response when the generated query contains dangerous operations."""
    sql_query: str = Field(description="The dangerous SQL query that was blocked")
    danger_reason: str = Field(description="Explanation of why this query is dangerous")
    safe_alternative: Optional[str] = Field(default=None, description="Suggested safe alternative query")


QueryResponse = Union[Success, InvalidRequest, DangerousQuery]