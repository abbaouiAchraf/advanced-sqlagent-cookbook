from pydantic_ai import Agent, RunContext, ModelRetry
from dataclasses import dataclass
from typing import List
import logging

from ..models.response_models import QueryResponse, Success, InvalidRequest, DangerousQuery
from ..database.manager import DatabaseManager
from ..config.azure_config import AzureOpenAIConfig
from ..safety.validators import SQLSafetyValidator
from ..safety.security import QueryAuditLog, RateLimiter

logger = logging.getLogger(__name__)


@dataclass
class DatabaseDeps:
    """Dependencies containing database connection and schema information."""
    db_manager: DatabaseManager
    schema_info: str
    table_names: List[str]
    audit_log: QueryAuditLog
    rate_limiter: RateLimiter


class EnhancedPydanticSQLAgent:
    """Enhanced SQL Agent using PydanticAI with comprehensive safety measures"""
    
    def __init__(self, db_manager: DatabaseManager, user_id: str = "default"):
        self.db_manager = db_manager
        self.user_id = user_id
        self.schema = db_manager.get_schema_info()
        self.audit_log = QueryAuditLog()
        self.rate_limiter = RateLimiter(max_queries_per_minute=30)
        
        # Initialize Azure OpenAI
        try:
            azure_config = AzureOpenAIConfig()
            self.azure_model = azure_config.create_model()
            logger.info(f"SQL Agent initialized with Azure OpenAI: {azure_config.deployment}")
        except Exception as e:
            logger.error(f"Failed to initialize Azure OpenAI: {e}")
            raise

        # Create dependencies object
        self.deps = DatabaseDeps(
            db_manager=db_manager,
            schema_info=self.schema.schema_info,
            table_names=self.schema.table_names,
            audit_log=self.audit_log,
            rate_limiter=self.rate_limiter
        )

        # Create PydanticAI agent with Azure OpenAI model and retry configuration
        self.agent = Agent[DatabaseDeps, QueryResponse](
            model=self.azure_model,
            result_type=QueryResponse,
            deps_type=DatabaseDeps,
            retries=3
        )

        self._setup_system_prompt()
        self._setup_validators()

    def _setup_system_prompt(self):
        """Setup dynamic system prompt with database schema and safety instructions"""
        @self.agent.system_prompt
        async def system_prompt(ctx: RunContext[DatabaseDeps]) -> str:
            # Get sample queries for better context
            sample_queries_text = "\n".join([
                f"Q: {query['question']}\nSQL: {query['sql']}" 
                for query in self.schema.sample_queries[:3]
            ])

            return f"""You are an expert SQL analyst that converts natural language questions into safe, efficient SQL queries.

DATABASE SCHEMA:
{ctx.deps.schema_info}

AVAILABLE TABLES: {', '.join(ctx.deps.table_names)}

EXAMPLE QUERIES:
{sample_queries_text}

CRITICAL SAFETY RULES:
1. ONLY generate SELECT queries - never INSERT, UPDATE, DELETE, DROP, CREATE, ALTER, etc.
2. Always validate queries are safe and don't contain dangerous operations
3. Use appropriate WHERE clauses when filtering data
4. Use JOINs when data from multiple tables is needed
5. Include LIMIT clauses for potentially large result sets
6. Use proper SQL syntax and formatting
7. Provide clear explanations of what the query does

RESPONSE GUIDELINES:
- If the question is clear and can be answered with available data: respond with Success
- If the question is unclear, ambiguous, or impossible to answer: respond with InvalidRequest
- If you detect any dangerous operations or patterns: respond with DangerousQuery

Your responses must always be one of: Success, InvalidRequest, or DangerousQuery.

Focus on generating accurate, safe, and efficient SQL queries based on the user's natural language questions."""

    def _setup_validators(self):
        """Setup output validators for comprehensive safety checking"""
        @self.agent.result_validator
        async def validate_output(ctx: RunContext[DatabaseDeps], result: QueryResponse) -> QueryResponse:
            if isinstance(result, Success):
                sql_query = result.sql_query.strip()

                if not sql_query:
                    raise ModelRetry("SQL query is empty. Please generate a valid SELECT query.")

                # Comprehensive safety validation
                is_safe, danger_reason, safe_alternative = SQLSafetyValidator.validate_query(sql_query)
                
                if not is_safe:
                    logger.warning(f"Unsafe query blocked: {danger_reason}")
                    ctx.deps.audit_log.log_query(
                        sql_query, 
                        user_id=self.user_id, 
                        status="blocked"
                    )
                    return DangerousQuery(
                        sql_query=sql_query,
                        danger_reason=danger_reason,
                        safe_alternative=safe_alternative
                    )

                # Validate SQL syntax using database
                is_valid, error = await ctx.deps.db_manager.validate_query(sql_query)
                if not is_valid:
                    logger.error(f"SQL syntax validation failed: {error}")
                    raise ModelRetry(f"Generated SQL has syntax errors: {error}. Please fix and regenerate.")

                logger.info(f"Query validation passed: {sql_query[:100]}...")

            return result

    async def query(self, question: str, limit_rows: int = 100, 
                   include_explanation: bool = True) -> QueryResponse:
        """Execute a natural language query with comprehensive safety measures"""
        
        # Rate limiting check
        if not self.rate_limiter.is_allowed():
            return InvalidRequest(
                error_message="Rate limit exceeded. Please wait before making more queries.",
                suggested_questions=["Try again in a few moments"]
            )

        try:
            logger.info(f"Processing query: {question}")
            
            # Run the agent to generate SQL
            result = await self.agent.run(question, deps=self.deps)
            
            # If it's a successful query, execute it
            if isinstance(result.data, Success):
                success, data, error, exec_time = await self.db_manager.execute_query(
                    result.data.sql_query, limit_rows
                )
                
                if success:
                    # Update result with execution data
                    result.data.data = data
                    result.data.row_count = len(data)
                    result.data.execution_time_ms = exec_time
                    
                    # Log successful query
                    self.audit_log.log_query(
                        result.data.sql_query,
                        user_id=self.user_id,
                        execution_time=exec_time,
                        row_count=len(data),
                        status="success"
                    )
                    
                    logger.info(f"Query executed successfully: {len(data)} rows in {exec_time:.2f}ms")
                else:
                    logger.error(f"Query execution failed: {error}")
                    return InvalidRequest(
                        error_message=f"Query execution failed: {error}",
                        suggested_questions=["Please try rephrasing your question or check the data requirements"]
                    )
            
            return result.data
            
        except Exception as e:
            logger.error(f"Error processing query '{question}': {str(e)}")
            return InvalidRequest(
                error_message=f"Error processing query: {str(e)}",
                suggested_questions=[
                    "Please try rephrasing your question",
                    "Make sure your question relates to the available data",
                    "Check if the requested information exists in the database"
                ]
            )

    def get_security_metrics(self) -> dict:
        """Get security metrics and audit information"""
        metrics = self.audit_log.get_security_metrics()
        metrics['rate_limit_remaining'] = self.rate_limiter.get_remaining_quota()
        metrics['suspicious_patterns'] = self.audit_log.detect_suspicious_patterns()
        return metrics

    def get_schema_summary(self) -> dict:
        """Get a summary of the database schema for users"""
        return {
            'tables': [
                {
                    'name': table.name,
                    'columns': [col['name'] for col in table.columns],
                    'row_count': table.row_count
                } for table in self.schema.tables
            ],
            'total_tables': len(self.schema.tables),
            'sample_queries': self.schema.sample_queries
        }