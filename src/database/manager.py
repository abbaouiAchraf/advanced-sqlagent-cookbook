from sqlalchemy import create_engine, text, inspect
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
import logging
from ..models.database_models import DatabaseSchema, TableSchema

logger = logging.getLogger(__name__)


class DatabaseManager:
    def __init__(self, connection_string: str):
        self.engine = create_engine(connection_string)
        self.schema = None
        self.sample_queries = [
            {
                'question': 'How many customers are there?',
                'sql': 'SELECT COUNT(*) as customer_count FROM customers'
            },
            {
                'question': 'Total revenue by customer',
                'sql': '''SELECT c.name, c.email, SUM(o.amount) as total_spent
                         FROM customers c
                         JOIN orders o ON c.id = o.customer_id
                         GROUP BY c.id, c.name, c.email
                         ORDER BY total_spent DESC'''
            },
            {
                'question': 'Top selling products',
                'sql': '''SELECT p.name, COUNT(oi.product_id) as sales_count
                         FROM products p
                         JOIN order_items oi ON p.id = oi.product_id
                         GROUP BY p.id, p.name
                         ORDER BY sales_count DESC
                         LIMIT 10'''
            }
        ]

    async def execute_query(self, sql_query: str, limit_rows: int = 100) -> Tuple[bool, Any, Optional[str], float]:
        """Execute SQL query and return (success, data, error, execution_time)"""
        start_time = datetime.now()

        try:
            if sql_query.strip().upper().startswith('SELECT') and 'LIMIT' not in sql_query.upper():
                sql_query = f"{sql_query.rstrip(';')} LIMIT {limit_rows}"

            with self.engine.connect() as conn:
                result = conn.execute(text(sql_query))
                rows = result.fetchall()
                columns = result.keys()

                data = [dict(zip(columns, row)) for row in rows]
                execution_time = (datetime.now() - start_time).total_seconds() * 1000

                return True, data, None, execution_time

        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            logger.error(f"Query execution failed: {e}")
            return False, [], str(e), execution_time

    async def validate_query(self, sql_query: str) -> Tuple[bool, Optional[str]]:
        """Validate SQL query without executing it"""
        try:
            with self.engine.connect() as conn:
                explain_query = f"EXPLAIN {sql_query}"
                conn.execute(text(explain_query))
                return True, None
        except Exception as e:
            return False, str(e)

    def get_schema_info(self) -> DatabaseSchema:
        """Get comprehensive database schema information"""
        try:
            inspector = inspect(self.engine)
            tables = []

            for table_name in inspector.get_table_names():
                columns = []
                primary_keys = []
                foreign_keys = []

                for column in inspector.get_columns(table_name):
                    columns.append({
                        'name': column['name'],
                        'type': str(column['type']),
                        'nullable': column['nullable']
                    })

                pk_constraint = inspector.get_pk_constraint(table_name)
                if pk_constraint:
                    primary_keys = pk_constraint['constrained_columns']

                for fk in inspector.get_foreign_keys(table_name):
                    foreign_keys.append({
                        'column': fk['constrained_columns'][0],
                        'references': f"{fk['referred_table']}.{fk['referred_columns'][0]}"
                    })

                row_count = self._get_table_row_count(table_name)

                table_schema = TableSchema(
                    name=table_name,
                    columns=columns,
                    primary_keys=primary_keys,
                    foreign_keys=foreign_keys,
                    row_count=row_count
                )
                tables.append(table_schema)

            schema = DatabaseSchema(
                tables=tables,
                sample_queries=self.sample_queries
            )
            self.schema = schema
            return schema

        except Exception as e:
            logger.error(f"Failed to get schema info: {e}")
            return DatabaseSchema(tables=[], sample_queries=self.sample_queries)

    def _get_table_row_count(self, table_name: str) -> Optional[int]:
        """Get approximate row count for a table"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
                return result.scalar()
        except Exception:
            return None

    def test_connection(self) -> bool:
        """Test database connection"""
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
                return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False